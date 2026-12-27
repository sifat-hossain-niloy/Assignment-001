"""H1: Do reports with larger final diffs receive more written review comments?

Defaults to the first 200 reports. To rerun after preparing all reports:
    python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv --spec-sensitivity
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator
import numpy as np
import pandas as pd
import seaborn as sns

import review_analysis as analysis
from review_analysis import PERMUTATIONS, SEED
from review_plots import (
    BLUE, INK, METRIC, MUTED, TEAL, comment_axis, dataset_label, figure, read_reports,
    single_panel, style_axes,
)


DEFAULT_CSV = Path("data/analysis/first_200/analysis_dataset.csv")
SIZE = "total_lines_changed"
# Round, fixed cutoffs isolate single-digit edits and pool the sparse upper tail.
EDGES = (0, 10, 50, 100, 200, np.inf)
LABELS = ("0–9", "10–49", "50–99", "100–199", "200+")


def load_data(path):
    reports = read_reports(path)  # Validates review counts and duplicate IDs.
    if SIZE not in reports or "change_number" not in reports:
        raise ValueError(f"Expected change_number and {SIZE} in analysis_dataset.csv")
    size = pd.to_numeric(reports[SIZE], errors="coerce")
    if not np.isfinite(size).all() or (size < 0).any() or (size % 1 != 0).any():
        raise ValueError(f"{SIZE} must contain nonnegative integers without gaps")
    reports[SIZE] = size.astype(int)
    if {"insertions", "deletions"} <= set(reports):
        if (reports[SIZE] != reports["insertions"] + reports["deletions"]).any():
            raise ValueError("Size disagrees with insertions + deletions")
    reports["size_group"] = pd.cut(size, EDGES, right=False, labels=LABELS)
    return reports


def spearman(reports, permutations=0):
    return analysis.spearman(reports, SIZE, permutations)


def group_summary(reports):
    return analysis.group_summary(reports, "size_group")


def scatter_plot(reports, rho, label, period):
    sizes, counts = reports[SIZE], reports[METRIC]
    coefficient = f"Spearman’s ρ = {rho:.3f}" if np.isfinite(rho) else "Spearman’s ρ is undefined"
    fig, ax = single_panel(
        "Change size and review comments",
        f"{coefficient}  •  {(counts == 0).sum():,} of {len(counts):,} reports received no written feedback.",
        label, period,
        "Each point represents one or more reports at the same coordinates. Dashed lines mark the size groups.",
        grid="y",
    )
    # A log(1 + x) fallback keeps zero-line changes visible on future exports.
    offset = int(sizes.min() == 0)
    scale = "log scale" if not offset else "log scale of 1 + lines"
    ax.set_xscale("log")
    low, high = sizes.min() + offset, sizes.max() + offset
    ax.set_xlim(low / 1.32, max(high * 1.32, low * 1.6))
    ticks = [m * 10**k for k in range(len(str(int(sizes.max())))) for m in (1, 2, 5)]
    ticks = ([0] if offset else []) + [x for x in ticks if sizes.min() <= x <= sizes.max()]
    if ticks:
        labels = [f"{x // 1000}k" if x >= 10_000 else f"{x:,}" for x in ticks]
        ax.set_xticks([x + offset for x in ticks], labels)
    ax.xaxis.set_minor_locator(NullLocator())
    for edge in EDGES[1:-1]:
        if sizes.min() < edge <= sizes.max():
            ax.axvline(edge - 0.5 + offset, color="#AABFC7", lw=1, ls=(0, (4, 4)), zorder=0)
    points = reports.groupby([SIZE, METRIC]).size().reset_index(name="frequency")
    # A smaller footprint keeps nearby line counts visible in dense exports.
    marker_scale = 0.45 if len(points) > 300 else 1
    for left, right, area, name in [(1, 2, 38, "1"), (2, 5, 100, "2–4"),
                                    (5, 10, 210, "5–9"), (10, np.inf, 430, "10+")]:
        subset = points[(points.frequency >= left) & (points.frequency < right)]
        if len(subset):
            ax.scatter(subset[SIZE] + offset, subset[METRIC], s=area * marker_scale, label=name,
                       color=TEAL, alpha=0.78, edgecolor="white", linewidth=0.65)
    # Keep the key outside the data area, even if a small change has the most comments.
    fig.subplots_adjust(top=0.64)
    ax.text(0, 1.10, "Reports per point", transform=ax.transAxes, color=MUTED,
            size=11, weight="bold", va="center")
    ax.legend(loc="center left", bbox_to_anchor=(0.17, 1.10), ncols=4,
              columnspacing=1.4, handletextpad=0.4, frameon=False, labelcolor=INK, fontsize=10)
    comment_axis(ax, int(counts.max()), axis="y")
    ax.set_xlabel(f"Lines changed in the latest patch set  ({scale})", color=INK, labelpad=10)
    return fig


def box_plot(reports, summary, label, period):
    return analysis.box_plot(reports, summary, label, period,
                             title="Review comments by change size", unit="line")


def project_sensitivity(reports):
    """Rerank each subset independently. Identify spec repositories by project only."""
    if "project" not in reports or reports.project.fillna("").str.strip().eq("").any():
        raise ValueError("Specification comparison requires a project for each report")
    specs = reports.project.str.endswith("-specs")
    correlations, groups = [], {}
    for scope, subset in (("all_projects", reports), ("excluding_specs", reports[~specs]),
                          ("specs_only", reports[specs])):
        summary = group_summary(subset)
        positive = subset[subset[METRIC] > 0].groupby("size_group", observed=False)[METRIC]
        summary["mean_if_feedback"] = positive.mean()
        summary["median_if_feedback"] = positive.median()
        groups[scope] = summary
        if scope == "specs_only":
            continue
        for minimum in EDGES[:2]:
            part = subset[subset[SIZE] >= minimum]
            rho, _ = spearman(part)
            correlations.append(dict(scope=scope, minimum_lines=minimum, reports=len(part),
                                     total_comments=part[METRIC].sum(), spearman_rho=rho))
    details = reports.loc[specs, ["change_number", "project", "size_group", SIZE, METRIC]].copy()
    ranks = reports[METRIC].rank(ascending=False, method="min")
    details["rank_by_comments"] = ranks[specs].astype(int)
    details = details.sort_values(["rank_by_comments", "change_number"])
    return pd.DataFrame(correlations), pd.concat(groups, names=["scope"]), details


def sensitivity_plot(correlations, groups, label, period):
    comparison = correlations[correlations.minimum_lines == 0].set_index("scope")
    full, other = comparison.loc["all_projects"], comparison.loc["excluding_specs"]
    subtitle = (f"Spearman’s ρ is {full.spearman_rho:.3f} across all projects and "
                f"{other.spearman_rho:.3f} after excluding {int(full.reports - other.reports):,} "
                "reports from specification projects.")
    fig = figure("How specification projects affect the size comparison", subtitle, label, period,
                 "Specification projects have names ending in “-specs”. Both series include reports with zero comments.")
    panels = [("mean", "Mean comments per report", "%.2f"),
              ("feedback_percent", "Reports with feedback", "%.1f%%")]
    series = [("all_projects", "All projects", TEAL), ("excluding_specs", "Excluding specification projects", BLUE)]
    positions = np.arange(len(LABELS))
    for index, (metric, title, fmt) in enumerate(panels):
        ax = fig.add_axes([0.145 + 0.425 * index, 0.17, 0.37, 0.435])
        style_axes(ax, "x")
        ax.set_title(title, loc="left", color=INK, fontsize=12, weight="bold", pad=12)
        for (scope, name, color), offset in zip(series, (-0.17, 0.17)):
            values = groups.loc[scope, metric]
            bars = ax.barh(positions + offset, values, height=0.28, color=color,
                           label=f"{name}  (n = {int(comparison.loc[scope, 'reports']):,})")
            ax.bar_label(bars, fmt=fmt, padding=5, color=INK, fontsize=10)
        ax.set_ylim(len(LABELS) - 0.5, -0.5)
        ax.set_yticks(positions, [f"{band} lines" for band in LABELS] if not index else [])
        ax.set_xlim(0, max(1, ax.get_xlim()[1] * 1.16))
        if index:
            ax.xaxis.set_major_formatter("{x:g}%")
    fig.legend(*ax.get_legend_handles_labels(), loc="center left", bbox_to_anchor=(0.135, 0.711),
               ncol=2, frameon=False, labelcolor=INK, fontsize=11, handlelength=1.2)
    return fig


def generate(path, output, *, spec_sensitivity=False):
    reports = load_data(path)
    if spec_sensitivity:
        correlations, groups, details = project_sensitivity(reports)
    label = dataset_label(path, len(reports))
    period = ""
    if "closed_utc" in reports:
        dates = pd.to_datetime(reports.closed_utc, utc=True)
        period = f"   /   {dates.min():%d %b %Y} – {dates.max():%d %b %Y} UTC".upper()

    rho, p = spearman(reports, PERMUTATIONS)
    # Exploratory sensitivity check only. Re-rank after removing the smallest band.
    larger = reports[reports[SIZE] >= EDGES[1]]
    sensitivity, _ = spearman(larger)
    results = pd.DataFrame([
        dict(scope="all_reports", reports=len(reports), spearman_rho=rho, p_two_sided=p,
             permutations=PERMUTATIONS, seed=SEED),
        dict(scope="exploratory_10_plus_lines", reports=len(larger), spearman_rho=sensitivity),
    ])
    summary = group_summary(reports)
    output.mkdir(parents=True, exist_ok=True)
    for name, table in [("correlation", results), ("size_groups", summary.reset_index())]:
        table.insert(0, "dataset", label)
        table.to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
        print(table.drop(columns="dataset").to_string(index=False))

    sns.set_theme(style="white", font="DejaVu Sans")
    for name, fig in [("size_scatter", scatter_plot(reports, rho, label, period)),
                      ("size_boxplot", box_plot(reports, summary, label, period))]:
        fig.savefig(output / f"{name}.png", dpi=300, facecolor="white")
        plt.close(fig)
    if spec_sensitivity:
        for name, table in [("sensitivity", correlations), ("sensitivity_groups", groups.reset_index()),
                            ("spec_reports", details)]:
            table.assign(dataset=label).to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
        print(correlations.to_string(index=False))
        fig = sensitivity_plot(correlations, groups, label, period)
        fig.savefig(output / "spec_sensitivity.png", dpi=300, facecolor="white")
        plt.close(fig)
    print(f"Saved H1 results in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input analysis_dataset.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: h1/ beside the input dataset")
    parser.add_argument("--spec-sensitivity", action="store_true",
                        help="Also compare results after excluding projects ending in -specs")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "h1",
                 spec_sensitivity=args.spec_sensitivity)
    except (OSError, ValueError) as error:
        parser.exit(1, f"H1 analysis stopped: {error}\n")
