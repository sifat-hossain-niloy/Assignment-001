"""H1: Do reports with larger final diffs receive more written review comments?

Defaults to the first 200 reports. To rerun after preparing all reports:
    python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, NullLocator, StrMethodFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from visualize_comments import (
    GRID, INK, METRIC, MUTED, TEAL, comment_axis, dataset_label, figure, read_reports,
)


DEFAULT_CSV = Path("data/analysis/first_200/analysis_dataset.csv")
SIZE = "total_lines_changed"
# Round, fixed cutoffs isolate single-digit edits and pool the sparse upper tail.
EDGES = (0, 10, 50, 100, 200, np.inf)
LABELS = ("0–9", "10–49", "50–99", "100–199", "200+")
PERMUTATIONS = 99_999
SEED = 202611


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
    """Average tied ranks. Optionally shuffle the count ranks for a two-sided test."""
    n = len(reports)
    # Twice the centered midranks are integers, so tied test statistics compare exactly.
    x, y = (2 * reports[[SIZE, METRIC]].rank(method="average") - (n + 1)).to_numpy(
        dtype=np.int64
    ).T
    norm = np.linalg.norm(x) * np.linalg.norm(y)
    if not norm:
        return np.nan, np.nan  # Empty subset or no variation in one variable.
    observed = x @ y
    rho = observed / norm
    if not permutations:
        return rho, np.nan

    rng = np.random.default_rng(SEED)
    extreme = 0
    for start in range(0, permutations, 512):
        batch = min(512, permutations - start)
        shuffled = rng.permuted(np.broadcast_to(y, (batch, n)), axis=1)
        extreme += np.count_nonzero(np.abs(shuffled @ x) >= abs(observed))
    return rho, (extreme + 1) / (permutations + 1)


def group_summary(reports):
    groups = reports.groupby("size_group", observed=False)[METRIC]
    result = groups.agg(reports="size", total_comments="sum", mean="mean", median="median",
                        with_feedback=lambda counts: (counts > 0).sum())
    result["feedback_percent"] = 100 * result["with_feedback"] / result["reports"]
    return result


def scatter_plot(reports, rho, label, period):
    sizes, counts = reports[SIZE], reports[METRIC]
    coefficient = f"Spearman’s ρ = {rho:.3f}" if np.isfinite(rho) else "Spearman’s ρ is undefined"
    fig, ax = figure(
        "Change size and review comments",
        f"{coefficient}  •  {(counts == 0).sum():,} of {len(counts):,} reports received no written feedback.",
        label, period,
        "Each point represents one or more reports at the same coordinates. Dashed lines mark the size groups.",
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
        ax.set_xticks([x + offset for x in ticks], [f"{x:,}" for x in ticks])
    ax.xaxis.set_minor_locator(NullLocator())
    for edge in EDGES[1:-1]:
        if sizes.min() < edge <= sizes.max():
            ax.axvline(edge - 0.5 + offset, color="#AABFC7", lw=1, ls=(0, (4, 4)), zorder=0)
    points = reports.groupby([SIZE, METRIC]).size().reset_index(name="frequency")
    for left, right, area, name in [(1, 2, 38, "1"), (2, 5, 100, "2–4"),
                                    (5, 10, 210, "5–9"), (10, np.inf, 430, "10+")]:
        subset = points[(points.frequency >= left) & (points.frequency < right)]
        if len(subset):
            ax.scatter(subset[SIZE] + offset, subset[METRIC], s=area, label=name,
                       color=TEAL, alpha=0.78, edgecolor="white", linewidth=0.65)
    # Keep the key outside the data area, even if a small change has the most comments.
    fig.subplots_adjust(top=0.64)
    ax.text(0, 1.10, "Reports per point", transform=ax.transAxes, color=MUTED,
            size=11, weight="bold", va="center")
    ax.legend(loc="center left", bbox_to_anchor=(0.17, 1.10), ncols=4,
              columnspacing=1.4, handletextpad=0.4, frameon=False, labelcolor=INK, fontsize=10)
    peak = max(counts.max(), 1)
    ax.set_ylim(-max(0.5, peak * 0.1), peak * 1.1)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=9, integer=True))
    ax.set_yticks([t for t in ax.get_yticks() if 0 <= t <= peak])
    ax.grid(axis="y", color=GRID)
    ax.set_xlabel(f"Lines changed in the latest patch set  ({scale})", color=INK, labelpad=10)
    ax.set_ylabel("Review comments per report", color=INK, labelpad=9)
    return fig


def box_plot(reports, summary, label, period):
    fig, ax = figure(
        "Review comments by change size",
        "Dark bars show medians, orange diamonds show means and circles show outliers.",
        label, period,
        "Boxes span the middle 50%. Whiskers extend to the last values within 1.5 × IQR. Multipliers show repeated outliers.",
        left=0.21,
    )
    fig.subplots_adjust(right=0.78, top=0.655)
    labels = []
    for i, (name, row) in enumerate(summary.iterrows()):
        values = reports.loc[reports.size_group == name, METRIC]
        labels.append(f"{name} lines  (n = {len(values):,})")
        if values.empty:
            continue
        boxes = ax.boxplot(
            values, positions=[i], orientation="horizontal", widths=0.52, manage_ticks=False,
            patch_artist=True, showmeans=True,
            boxprops=dict(facecolor="#B9E3DE", edgecolor=TEAL, linewidth=1.6),
            whiskerprops=dict(color=TEAL, linewidth=1.6), capprops=dict(color=TEAL, linewidth=1.6),
            medianprops=dict(color=INK, linewidth=3.2),
            meanprops=dict(marker="D", markerfacecolor="#DB621B", markeredgecolor="white",
                           markersize=8, zorder=4),
            flierprops=dict(marker="o", markerfacecolor="white", markeredgecolor=TEAL,
                            markeredgewidth=1.4),
        )
        x, freq = np.unique(boxes["fliers"][0].get_xdata(), return_counts=True)
        for value, count in zip(x, freq):
            if count > 1:
                ax.annotate(f"×{count}", (value, i), xytext=(0, 8), textcoords="offset points",
                            ha="center", fontsize=9, color=TEAL, weight="bold")
        ax.text(1.21, i, f"{int(row.with_feedback):,} / {int(row.reports):,}   ({row.feedback_percent:.1f}%)",
                transform=ax.get_yaxis_transform(), color=INK, ha="right", va="center", size=11)
    ax.text(1.21, 1.025, "With feedback", transform=ax.transAxes, ha="right", color=MUTED,
            fontsize=11, weight="bold")
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.6)
    comment_axis(ax, 0, int(reports[METRIC].max()))
    ax.grid(axis="x", color=GRID)
    return fig


def generate(path, output):
    reports = load_data(path)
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
    print(f"Saved H1 results in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input analysis_dataset.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: h1/ beside the input dataset")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "h1")
    except (OSError, ValueError) as error:
        parser.exit(1, f"H1 analysis stopped: {error}\n")
