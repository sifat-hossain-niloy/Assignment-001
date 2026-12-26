"""Plot review_comment_count from a report_counts.csv produced by classify_comments.py.

Default: the first 200 reports. For the full export, use
    python visualize_comments.py --csv data/analysis/all/report_counts.csv
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save figures without opening a GUI.
import matplotlib.pyplot as plt
from matplotlib.cbook import boxplot_stats
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import numpy as np
import pandas as pd
import seaborn as sns


DEFAULT_CSV = Path("data/analysis/first_200/report_counts.csv")
METRIC = "review_comment_count"
INK, MUTED, GRID = "#172E45", "#506579", "#DDE6EA"
BLUE, TEAL = "#416795", "#007D76"


def read_reports(path):
    reports = pd.read_csv(path)
    if reports.empty or METRIC not in reports:
        raise ValueError(f"Expected at least one report with a {METRIC} column")
    if "change_number" in reports:
        ids = reports["change_number"]
        if ids.isna().any() or ids.duplicated().any():
            raise ValueError("Each report needs a unique change_number")
    values = pd.to_numeric(reports[METRIC], errors="coerce")
    if not np.isfinite(values).all() or (values < 0).any() or (values % 1 != 0).any():
        raise ValueError(f"{METRIC} must contain nonnegative integer counts without gaps")
    reports[METRIC] = values.astype(int)
    return reports


def summarize(values):
    """Use linear interpolation for quartiles and n - 1 for sample variance."""
    n = len(values)
    zeros = int((values == 0).sum())
    return {
        "reports": n,
        "total_review_comments": int(values.sum()),
        "mean": values.mean(),
        "sample_std_dev": values.std(ddof=1),
        "min": values.min(),
        "q1": values.quantile(0.25, interpolation="linear"),
        "median": values.median(),
        "q3": values.quantile(0.75, interpolation="linear"),
        "max": values.max(),
        "zero_reports": zeros,
        "zero_percent": zeros * 100 / n if n else None,
    }


def dataset_label(path, count):
    folder = path.parent.name
    if folder == f"first_{count}":
        return f"Sample  /  First {count:,} reports by closure time"
    if folder == "all":
        return f"Full dataset  /  {count:,} reports"
    return f"Sample  /  {count:,} reports"


def figure(title, subtitle, label, period, note, *, left=0.09):
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.subplots_adjust(left=left, right=0.95, top=0.685, bottom=0.205)
    fig.text(0.055, 0.917, "OPENDEV GERRIT" + period, color=TEAL, size=11, weight="bold")
    fig.text(0.945, 0.917, label.upper(), color=MUTED, size=11, weight="bold", ha="right")
    fig.text(0.055, 0.815, title, size=23, color=INK, weight="bold")
    fig.text(0.055, 0.748, subtitle, size=13, color=MUTED)
    fig.add_artist(plt.Line2D([0.055, 0.945], [0.087, 0.087], color=GRID, lw=1))
    fig.text(0.055, 0.043, note, color=MUTED, size=10)
    ax.set_xlabel("Review comments per report", labelpad=10, color=INK)
    ax.tick_params(colors=INK, labelsize=11)
    ax.set_axisbelow(True)
    sns.despine(ax=ax, left=True, bottom=True)
    return fig, ax


def comment_axis(ax, start, end):
    ax.set_xlim(start - 0.65, end + 0.65)
    if end - start <= 20:
        ax.set_xticks(range(start, end + 1))
    else:
        ax.xaxis.set_major_locator(MaxNLocator(nbins=14, integer=True))


def histogram(values, label, period, *, positive=False):
    n = len(values)
    if positive:
        title = "Reports with at least one review comment"
        subtitle = "No reports received a review comment."
        if n:
            ones = int((values == 1).sum())
            subtitle = (f"{ones:,} of {n:,} reports ({ones / n:.1%}) received exactly one "
                        f"comment. The median was {values.median():g}.")
    else:
        title = "Review comments per report"
        zeros = int((values == 0).sum())
        subtitle = f"{zeros:,} of {n:,} reports ({zeros / n:.1%}) received no review comments."
        if zeros < n:
            subtitle += f" The other {n - zeros:,} received {values.sum():,} in total."
    fig, ax = figure(
        title, subtitle, label, period,
        "Reviewer feedback across all patch sets. Excludes owner replies, bots, standalone votes and acknowledgements."
    )
    if values.empty:
        ax.set_axis_off()
        return fig
    # One bin per integer. Keep gaps for counts with no observations.
    start, end = int(positive), int(values.max())
    sns.histplot(x=values, discrete=True, stat="count", shrink=0.8, color=TEAL,
                 alpha=1, linewidth=0, ax=ax)
    highest = max(bar.get_height() for bar in ax.patches)
    for bar in ax.patches:
        x = bar.get_x() + bar.get_width() / 2
        height = int(bar.get_height())
        if np.isclose(x, 0):
            bar.set_facecolor(BLUE)
        if height and end - start <= 20:
            ax.annotate(f"{height:,}", (x, height), xytext=(0, 5), textcoords="offset points",
                        ha="center", va="bottom", size=11, weight="bold", color=INK)
    comment_axis(ax, start, end)
    ax.set_ylim(0, highest * 1.13)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, integer=True))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_ylabel("Number of reports", color=INK, labelpad=10)
    ax.grid(axis="y", color=GRID)
    return fig


def box_plot(counts, positive, label, period):
    groups = [("All reports", counts, BLUE)]
    if not positive.empty:
        groups.append(("With feedback", positive, TEAL))
    note = "Whiskers extend to the last values within 1.5 × IQR. Dots mark outlying values."
    show_multipliers = counts.max() <= 20
    if show_multipliers:
        note += " Multipliers show repeats."
    fig, ax = figure(
        "Review comment distributions", "Each box spans the middle 50% of reports. The dark line marks the median.",
        label, period, note, left=0.235,
    )
    labels = []
    for i, (name, values, color) in enumerate(groups):
        stats = boxplot_stats(values.to_numpy(), whis=1.5)[0]
        ax.bxp([stats], positions=[i], widths=0.4, orientation="horizontal", patch_artist=True,
               showfliers=False, manage_ticks=False,
               boxprops={"facecolor": color + "35", "edgecolor": color, "linewidth": 2},
               whiskerprops={"color": color, "linewidth": 1.8},
               capprops={"color": color, "linewidth": 1.8},
               medianprops={"color": INK, "linewidth": 3.5})
        # Show overlapping outliers at their exact x positions without random jitter.
        outliers, freq = np.unique(stats["fliers"], return_counts=True)
        ax.scatter(outliers, [i] * len(outliers), facecolor="white", edgecolor=color,
                   s=58, linewidth=1.8, zorder=3)
        for x, n in zip(outliers, freq):
            if n > 1 and show_multipliers:
                ax.annotate(f"×{n}", (x, i), xytext=(0, 10), textcoords="offset points",
                            ha="center", size=10, color=color, weight="bold")
        labels.append(f"{name} (n = {len(values):,})\nMedian {stats['med']:g}")
    comment_axis(ax, 0, int(counts.max()))
    ax.set_yticks(range(len(groups)), labels, linespacing=1.7)
    ax.set_ylim(len(groups) - 0.45, -0.55)
    ax.grid(axis="x", color=GRID)
    return fig


def generate(path, output_dir, label=None):
    reports = read_reports(path)
    counts = reports[METRIC]
    positive = counts[counts > 0]
    label = label or dataset_label(path, len(counts))
    period = ""
    if "closed_utc" in reports:
        dates = pd.to_datetime(reports["closed_utc"].str[:10], format="%Y-%m-%d")
        period = f"   /   {dates.min():%d %b %Y} – {dates.max():%d %b %Y} UTC".upper()
    stats = pd.DataFrame([
        {"dataset": label, "group": "all_reports", **summarize(counts)},
        {"dataset": label, "group": "with_feedback", **summarize(positive)},
    ])
    output_dir.mkdir(parents=True, exist_ok=True)
    stats.to_csv(output_dir / "descriptive_statistics.csv", index=False, float_format="%.10g")
    print(stats.drop(columns="dataset").to_string(index=False))
    sns.set_theme(style="white", font="DejaVu Sans")
    for filename, fig in [
        ("review_histogram.png", histogram(counts, label, period)),
        ("feedback_histogram.png", histogram(positive, label, period, positive=True)),
        ("review_boxplot.png", box_plot(counts, positive, label, period)),
    ]:
        fig.savefig(output_dir / filename, dpi=300, facecolor="white")
        plt.close(fig)
    print(f"Saved figures and statistics in {output_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input report_counts.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: figures/ beside the input CSV")
    parser.add_argument("--label", help="Override the dataset label for a custom sample")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "figures", args.label)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Plotting stopped: {error}\n")


if __name__ == "__main__":
    main()
