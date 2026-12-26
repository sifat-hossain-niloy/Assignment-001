"""H3: Compare written feedback after the first completed PS1 Zuul check.

Use the analysis dataset and sibling classified_comments.csv from the same run.
For all reports: python analyze_h3.py --csv data/analysis/all/analysis_dataset.csv
"""

import argparse
import csv
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from prepare_dataset import BUILD_RESULT, CHECK_TAG, ZUUL_ID, utc
from review_analysis import PERMUTATIONS, SEED, box_plot, group_summary
from visualize_comments import BLUE, GRID, INK, METRIC, TEAL, dataset_label, figure, read_reports


DEFAULT_CSV = Path("data/analysis/first_200/analysis_dataset.csv")
CI = "initial_ci_result"
TIME = "initial_ci_timestamp_utc"
POST = "post_ci_review_comment_count"
GROUPS = ["FAILED", "PASSED"]
JOB = re.compile(r"^- (\S+) .*? : (\w+)", re.M)


def load_data(path):
    reports = read_reports(path)
    required = {"change_number", CI, TIME, POST, "initial_ci_message_id", "initial_ci_missing_reason"}
    if not required.issubset(reports):
        raise ValueError(f"Missing analysis columns: {sorted(required - set(reports))}")
    if not reports[CI].isin(GROUPS + ["MISSING"]).all():
        raise ValueError("Expected FAILED, PASSED or MISSING for every initial check")
    missing = reports[CI] == "MISSING"
    fields = [POST, TIME, "initial_ci_message_id"]
    if reports.loc[missing, fields].notna().any().any() or reports.loc[~missing, fields].isna().any().any():
        raise ValueError("Only reports with missing CI should have blank post-CI fields")
    counts = pd.to_numeric(reports.loc[~missing, POST], errors="coerce")
    if (not np.isfinite(counts).all() or (counts < 0).any() or (counts % 1 != 0).any()
            or (counts > reports.loc[~missing, METRIC]).any()):
        raise ValueError("Invalid post-CI review count")
    valid = reports.loc[~missing].copy()
    valid[POST] = counts.astype(int)
    valid[CI] = pd.Categorical(valid[CI], categories=GROUPS, ordered=True)
    return valid, reports.loc[missing].copy()


def mann_whitney(failed, passed, permutations=PERMUTATIONS, seed=SEED):
    """U for failures, midranks for ties. Shuffle group labels conditional on counts."""
    m, n = len(failed), len(passed)
    if not m or not n:
        raise ValueError("The Mann–Whitney comparison requires both CI groups")
    pooled = pd.Series(np.concatenate([failed, passed]))
    # Summing twice-centered ranks in the failed group gives 2U - mn exactly.
    centered = (2 * pooled.rank(method="average") - (m + n + 1)).to_numpy(dtype=np.int64)
    observed = int(centered[:m].sum())
    rng = np.random.default_rng(seed)
    extreme = 0
    for start in range(0, permutations, 512):
        batch = min(512, permutations - start)
        shuffled = rng.permuted(np.broadcast_to(centered, (batch, m + n)), axis=1)
        extreme += np.count_nonzero(np.abs(shuffled[:, :m].sum(axis=1)) >= abs(observed))
    u = (observed + m * n) / 2
    return dict(failed_n=m, passed_n=n, u_failed=u, u_passed=m * n - u,
                p_two_sided=(extreme + 1) / (permutations + 1),
                rank_biserial_failed_minus_passed=observed / (m * n),
                probability_failed_higher_half_ties=u / (m * n),
                permutations=permutations, seed=seed)


def wilson(k, n):
    """95% Wilson interval for the fraction of reports receiving feedback."""
    z = NormalDist().inv_cdf(0.975)
    center = (k + z*z / 2) / (n + z*z)
    margin = z * math.sqrt(k * (n - k) / n + z*z / 4) / (n + z*z)
    return max(0, center - margin), min(1, center + margin)


def compare(valid):
    failed, passed = [valid.loc[valid[CI] == group, POST].to_numpy() for group in GROUPS]
    stats = mann_whitney(failed, passed)
    summary = group_summary(valid, CI, metric=POST)
    for group, row in summary.iterrows():
        lo, hi = wilson(row.with_feedback, row.reports)
        summary.loc[group, "feedback_percent_low95"] = 100 * lo
        summary.loc[group, "feedback_percent_high95"] = 100 * hi
    # Newcombe's independent-proportions interval, using the Wilson limits.
    f, p = summary.loc["FAILED"], summary.loc["PASSED"]
    gap = f.feedback_percent - p.feedback_percent
    stats.update(
        rate_difference_pp=gap,
        rate_difference_low95_pp=gap - math.hypot(f.feedback_percent - f.feedback_percent_low95,
                                                  p.feedback_percent_high95 - p.feedback_percent),
        rate_difference_high95_pp=gap + math.hypot(f.feedback_percent_high95 - f.feedback_percent,
                                                   p.feedback_percent - p.feedback_percent_low95),
    )
    return summary, stats


def read_history(path):
    """Read relevant timeline records once, retaining both review sources."""
    reviews, checks = defaultdict(list), defaultdict(list)
    csv.field_size_limit(32 * 1024 * 1024)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            number = int(row["change_number"])
            if row["decision"] == "included":
                reviews[number].append(row)
            if (row["source"] == "message" and row["tag"] == CHECK_TAG
                    and row["author_id"] == str(ZUUL_ID)):
                match = BUILD_RESULT.search(row["raw_text"])
                if match:
                    checks[number].append(dict(
                        time=utc(row["timestamp_utc"]), patch_set=int(row["patch_set"]),
                        result="PASSED" if match[1].lower() == "succeeded" else "FAILED",
                        record_id=row["record_id"], raw=row["raw_text"],
                    ))
    return reviews, checks


def job_issues(raw):
    """Preserve job labels as evidence. A timeout or a rerun cannot diagnose the cause."""
    issues, nonvoting = [], []
    for line in raw.splitlines():
        match = JOB.match(line)
        if match and match[2] not in {"SUCCESS", "SKIPPED"}:
            target = nonvoting if "(non-voting)" in line else issues
            target.append(f"{match[1]} {line.split(' : ', 1)[1].split(' in ', 1)[0]}")
    return " | ".join(issues), " | ".join(nonvoting)


def audit_history(valid, path):
    reviews, checks = read_history(path)
    audit, feedback = [], []
    for report in valid.to_dict("records"):
        number, start = report["change_number"], utc(report[TIME])
        history = sorted(checks[number], key=lambda e: e["time"])
        first = [e for e in history if e["patch_set"] == 1]
        initial = next((e for e in first if e["record_id"] == report["initial_ci_message_id"]), None)
        if (not initial or initial["time"] != start or initial["result"] != report[CI]
                or first[0]["time"] != start
                or any(e["time"] == start and e["result"] != report[CI] for e in first)):
            raise ValueError(f"Initial Zuul result mismatch for {number}")
        later_passes = [e for e in history if e["result"] == "PASSED" and e["time"] > start]
        later = later_passes[0]["time"] if later_passes else None
        issues, nonvoting = job_issues(initial["raw"])
        records = sorted(reviews[number], key=lambda row: row["timestamp_utc"])
        ids = {(r["source"], r["record_id"]) for r in records}
        if len(records) != report[METRIC] or len(ids) != len(records):
            raise ValueError(f"Review count mismatch or duplicate review for {number}")
        times = []
        for row in records:
            time = utc(row["timestamp_utc"])
            if time <= start:
                continue
            times.append(time)
            feedback.append(dict(
                change_number=number, initial_ci_result=report[CI], initial_ci_timestamp_utc=start,
                timestamp_utc=time, patch_set=row["patch_set"], source=row["source"],
                record_id=row["record_id"], file_path=row["file_path"],
                after_later_pass=bool(later is not None and time > later),
                tied_with_later_pass=time == later, text=row["clean_text"],
            ))
        if len(times) != report[POST]:
            raise ValueError(f"Post-CI count mismatch for {number}")
        audit.append(dict(
            change_number=number, project=report.get("project"), url=report.get("url"),
            initial_ci_result=report[CI], initial_ci_timestamp_utc=start,
            initial_ci_message_id=initial["record_id"], initial_job_issues=issues,
            initial_nonvoting_issues=nonvoting, post_ci_review_comment_count=len(times),
            first_post_ci_review_utc=times[0] if times else None,
            first_later_pass_utc=later,
            first_later_pass_patch_set=later_passes[0]["patch_set"] if later_passes else None,
            later_pass_on_ps1=any(e["patch_set"] == 1 for e in later_passes),
            reviews_after_later_pass=sum(t > later for t in times) if later is not None else 0,
            reviews_tied_with_later_pass=times.count(later),
        ))
    return pd.DataFrame(audit), pd.DataFrame(feedback, columns=[
        "change_number", CI, TIME, "timestamp_utc", "patch_set", "source", "record_id",
        "file_path", "after_later_pass", "tied_with_later_pass", "text",
    ])


def rate_plot(summary, label, period, excluded):
    n = summary.reports.sum()
    fig, ax = figure(
        "Reports receiving feedback after CI",
        f"At least one qualifying comment after the first check. {n:,} reports compared, {excluded:,} missing results excluded.",
        label, period,
        "Dots show the percentage of reports with feedback. Lines show 95% Wilson intervals for each group.",
        left=0.18,
    )
    fig.subplots_adjust(right=0.745, top=0.65, bottom=0.245)
    for i, (group, color) in enumerate(zip(GROUPS, [BLUE, TEAL])):
        row = summary.loc[group]
        low, high = row.feedback_percent_low95, row.feedback_percent_high95
        ax.hlines(i, low, high, color=color, linewidth=3)
        ax.vlines([low, high], i - 0.055, i + 0.055, color=color, lw=2)
        ax.scatter(row.feedback_percent, i, color=color, edgecolor="white", linewidth=2, s=175, zorder=3)
        ax.text(1.04, i, f"{row.feedback_percent:.1f}%    ({int(row.with_feedback):,}/{int(row.reports):,})",
                transform=ax.get_yaxis_transform(), va="center", size=13, color=INK, weight="bold")
    ax.set_xlim(0, min(100, 10 * math.ceil((summary.feedback_percent_high95.max() + 2) / 10)))
    ax.set_ylim(1.55, -0.55)
    ax.set_yticks([0, 1], ["Failed", "Passed"], weight="bold")
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xlabel("Reports with post-CI feedback", labelpad=10, color=INK)
    ax.grid(axis="x", color=GRID)
    return fig


def generate(path, output):
    valid, missing = load_data(path)
    summary, stats = compare(valid)
    audit, feedback = audit_history(valid, path.with_name("classified_comments.csv"))
    count = len(valid) + len(missing)
    label = dataset_label(path, count)
    period = ""
    if "closed_utc" in valid:
        dates = pd.to_datetime(pd.concat([valid.closed_utc, missing.closed_utc]), utc=True)
        period = f"   /   {dates.min():%d %b %Y} – {dates.max():%d %b %Y} UTC".upper()
    output.mkdir(parents=True, exist_ok=True)
    for name, table in [
        ("mann_whitney", pd.DataFrame([stats])), ("ci_groups", summary.reset_index()),
        ("missing_ci", missing), ("ci_history", audit), ("post_ci_reviews", feedback),
    ]:
        table.insert(0, "dataset", label)
        table.to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
    print(summary.to_string())
    print(f"U (failed) = {stats['u_failed']}, p = {stats['p_two_sided']:.5f}, "
          f"rank-biserial = {stats['rank_biserial_failed_minus_passed']:.5f}")
    print(f"Excluded {len(missing)} reports with missing CI.")
    failed = audit[audit[CI] == "FAILED"]
    print(f"{failed.later_pass_on_ps1.sum()} failures later passed on PS1. "
          f"{failed.reviews_after_later_pass.sum()} of {failed[POST].sum()} comments after failure "
          "came after a subsequent passing check on any patch set.")

    sns.set_theme(style="white", font="DejaVu Sans")
    for name, fig in [
        ("feedback_rates", rate_plot(summary, label, period, len(missing))),
        ("post_ci_boxplot", box_plot(valid, summary, label, period, title="Review comments after the first CI result",
                                     unit="", metric=POST, xlabel="Post-CI review comments per report")),
    ]:
        fig.savefig(output / f"{name}.png", dpi=300, facecolor="white")
        plt.close(fig)
    print(f"Saved H3 results in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input analysis_dataset.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: h3/ beside the analysis dataset")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "h3")
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.exit(1, f"H3 analysis stopped: {error}\n")
