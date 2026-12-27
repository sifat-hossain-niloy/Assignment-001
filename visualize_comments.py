"""Plot the full OpenDev review distribution, or supply another report_counts.csv with --csv."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save figures without opening a GUI.
import matplotlib.pyplot as plt
from matplotlib.cbook import boxplot_stats
from matplotlib.ticker import MaxNLocator, PercentFormatter, StrMethodFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from review_plots import (
    BLUE, GRID, INK, METRIC, MUTED, TEAL, comment_axis, dataset_label, figure,
    plot_outliers, read_reports, style_axes,
)


DEFAULT_CSV = Path("data/analysis/all/report_counts.csv")
RANGE_STARTS = (0, 1, 2, 3, 5, 10, 20, 50, 100)
TOP_PERCENTAGES = (1, 5, 10)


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
        "p90": values.quantile(0.90, interpolation="linear"),
        "p95": values.quantile(0.95, interpolation="linear"),
        "p99": values.quantile(0.99, interpolation="linear"),
        "max": values.max(),
        "zero_reports": zeros,
        "zero_percent": zeros * 100 / n if n else None,
    }


def by_range(counts):
    """Use disjoint left-closed intervals, retaining empty ranges and the open tail."""
    edges = [*RANGE_STARTS, np.inf]
    labels = [str(lo) if hi == lo + 1 else f"{lo}–{hi - 1}"
              for lo, hi in zip(RANGE_STARTS, RANGE_STARTS[1:])]
    labels.append(f"{RANGE_STARTS[-1]}+")
    categories = pd.cut(counts, bins=edges, right=False, labels=labels)
    groups = counts.groupby(categories, observed=False).agg(reports="size", review_comments="sum")
    groups["report_percent"] = 100 * groups.reports / len(counts)
    groups["comment_percent"] = 100 * groups.review_comments / counts.sum() if counts.sum() else np.nan
    return groups.rename_axis("comments_per_report").reset_index()


def concentration(counts):
    """Rank all reports, including zeros, from most to fewest comments."""
    ranked = np.sort(counts.to_numpy())[::-1]
    n = len(ranked)
    cumulative = np.r_[0, ranked.cumsum()]
    total = cumulative[-1]
    curve = pd.DataFrame({
        "reports": np.arange(n + 1),
        "report_percent": 100 * np.arange(n + 1) / n,
        "review_comments": cumulative,
        "comment_percent": 100 * cumulative / total if total else np.nan,
    })
    # Nearest whole report, halves rounded up. A tie has the same contribution
    # regardless of which report at the cutoff is included.
    cutoffs = [max(1, (p * n + 50) // 100) for p in TOP_PERCENTAGES]
    shares = curve.iloc[cutoffs].reset_index(drop=True)
    shares.insert(0, "top_percent", TOP_PERCENTAGES)
    shares["cutoff_comments"] = ranked[np.array(cutoffs) - 1]
    return curve, shares


def histogram(values, label, period, *, positive=False):
    n = len(values)
    start = int(positive)
    title = "Review comments among reports with feedback" if positive else "Review comments per report"
    if not n:
        return figure(title, "No reports received review comments.", label, period,
                      "The distribution among reports with feedback is empty.")
    first = int((values == start).sum())
    if positive:
        subtitle = (f"{first:,} of {n:,} reports with feedback ({first / n:.1%}) received "
                    f"one comment. The median was {values.median():g}.")
    else:
        subtitle = (f"{first:,} of {n:,} reports ({first / n:.1%}) received no review comments. "
                    f"The maximum was {values.max():,}.")
    end = int(values.max())
    # Non-overlapping panels give the sparse tail its own linear frequency axis.
    # The last panel uses equal-width integer bins and keeps gaps in the data.
    panels = [(start, end + 1, 1)]
    note = "Each bar represents one possible comment count. All observations are included."
    if end >= 20:
        step = max(1, int(np.ceil((end - 19) / 23)))
        stop = 20 + step * ((end - 20) // step + 1)
        panels = [(start, 10, 1), (10, 20, 1), (20, stop, step)]
        note = "Each panel has its own vertical scale. Bar labels show report counts. Empty bins have no reports."
    fig = figure(title, subtitle, label, period, note)
    grid = fig.add_gridspec(1, len(panels), left=0.09, right=0.95, bottom=0.22,
                            top=0.59 if len(panels) > 1 else 0.69, wspace=0.24,
                            width_ratios=[1, 1, 1.37] if len(panels) > 1 else [1])
    for i, (lo, hi, step) in enumerate(panels):
        ax = fig.add_subplot(grid[i])
        style_axes(ax, "y")
        subset = values[(values >= lo) & (values < hi)]
        if len(panels) > 1:
            heading = f"{lo}–{hi - 1} comments" if i < 2 else f"{lo}+ comments"
            unit = "one bar per count" if step == 1 else f"bins of {step} comments"
            ax.text(0, 1.22, heading, transform=ax.transAxes, weight="bold", size=13, color=INK)
            ax.text(0, 1.105, f"{len(subset):,} reports  ·  {unit}",
                    transform=ax.transAxes, size=10, color=MUTED)
        bins = np.arange(lo, hi + 1, step) - 0.5
        freq, _, bars = ax.hist(subset, bins=bins, rwidth=0.8 if step == 1 else 0.94,
                                facecolor=TEAL, edgecolor="none")
        if lo == 0:
            bars[0].set_facecolor(BLUE)
        for bar, count in zip(bars, freq):
            if count:
                ax.annotate(f"{int(count):,}", (bar.get_x() + bar.get_width() / 2, count),
                            xytext=(0, 4), textcoords="offset points", ha="center", va="bottom",
                            color=INK, weight="bold", size=9.5 if len(freq) <= 12 else 9)
        ax.set_ylim(0, max(1, freq.max()) * 1.16)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        if step == 1:
            ax.set_xticks(range(lo, hi, 1 if len(freq) <= 15 else 2))
        else:
            ax.set_xticks(range(lo, hi, step * int(np.ceil(len(freq) / 6))))
        ax.set_xlim(bins[0], bins[-1])
        ax.axhline(0, color=MUTED, linewidth=0.8)
    fig.text(0.026, 0.41 if len(panels) > 1 else 0.455, "Reports", rotation=90,
             va="center", color=INK, size=12)
    fig.text(0.52, 0.135, "Review comments per report", color=INK, ha="center", size=12)
    return fig


def box_plot(counts, positive, label, period):
    groups = [("All reports", counts, BLUE)]
    if not positive.empty:
        groups.append(("With feedback", positive, TEAL))
    end = int(counts.max())
    subtitle = "Boxes show the middle 50% of reports. The dark line marks the median."
    note = "Whiskers reach the last observations within 1.5 × IQR. All outliers are plotted, with equal values spread vertically."
    fig = figure("Spread of review comments", subtitle, label, period, note)
    ax = fig.add_axes([0.265, 0.225, 0.68, 0.46])
    style_axes(ax, "x")
    comment_axis(ax, end)
    for i, (name, values, color) in enumerate(groups):
        stats = boxplot_stats(values.to_numpy(), whis=1.5)[0]
        # Draw the standard box, then draw every flier at its true comment count.
        ax.bxp([stats], positions=[i], widths=0.36, orientation="horizontal", patch_artist=True,
               showfliers=False, manage_ticks=False,
               boxprops={"facecolor": color + "30", "edgecolor": color, "linewidth": 2},
               whiskerprops={"color": color, "linewidth": 1.8},
               capprops={"color": color, "linewidth": 1.8},
               medianprops={"color": INK, "linewidth": 3.5})
        if len(stats["fliers"]):
            plot_outliers(ax, stats["fliers"], i, color)
            ax.annotate(f"{end:,}", (end, i), xytext=(0, 11), textcoords="offset points",
                        ha="center", size=10, color=INK, weight="bold")
        for offset, text, size, weight, tint in [
            (-0.16, name, 13, "bold", color),
            (0.01, f"{len(values):,} reports", 11, "normal", MUTED),
            (0.18, f"Median {stats['med']:g}   ·   Q1–Q3   {stats['q1']:g}–{stats['q3']:g}",
             10.5, "normal", INK),
        ]:
            ax.text(-0.308, i + offset, text, transform=ax.get_yaxis_transform(),
                    va="center", color=tint, size=size, weight=weight)
    ax.set_yticks([])
    ax.set_ylim(len(groups) - 0.5, -0.5)
    if len(groups) > 1:
        ax.axhline(0.5, color=GRID, lw=0.9)
    return fig


def grouped_bars(groups, label, period):
    n = groups.reports.sum()
    total = groups.review_comments.sum()
    high = groups.iloc[RANGE_STARTS.index(10):]
    title = "Reports and review comments by range"
    if total:
        subtitle = (f"Reports with 10 or more comments made up {high.reports.sum() / n:.1%} "
                    f"of reports and received {high.review_comments.sum() / total:.1%} of comments.")
    else:
        subtitle = "Every report had zero comments. Comment shares are undefined."
    fig = figure(title, subtitle, label, period,
                 "Each color uses its own total. Labels show the percentage followed by the count in parentheses.",
                 size=(12.6, 8.8))
    ax = fig.add_axes([0.15, 0.175, 0.795, 0.515])
    style_axes(ax, "x")
    y = np.arange(len(groups))
    peak = groups[["report_percent", "comment_percent"]].max().max()
    for offset, column, count, legend, color in [
        (-0.178, "report_percent", "reports", f"Reports  (n = {n:,})", BLUE),
        (0.178, "comment_percent", "review_comments", f"Review comments  (n = {total:,})", TEAL),
    ]:
        if groups[column].isna().all():
            continue
        bars = ax.barh(y + offset, groups[column], height=0.30, color=color, label=legend)
        for bar, amount in zip(bars, groups[count]):
            width = bar.get_width()
            ax.annotate(f"{width:.2f}%  ({amount:,})", (width, bar.get_y() + bar.get_height()/2),
                        xytext=(6, 0), textcoords="offset points", va="center", color=color,
                        weight="bold", size=10)
    ax.set_xlim(0, peak * 1.23)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8, steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_ylim(len(groups) - 0.5, -0.5)
    ax.set_yticks(y, groups.comments_per_report, weight="bold", fontsize=11)
    ax.set_ylabel("Review comments per report", labelpad=13)
    ax.set_xlabel("Share of total", labelpad=9)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.025), borderaxespad=0, handlelength=1.2,
              ncol=2, frameon=False, labelcolor=INK, fontsize=11)
    return fig


def concentration_plot(curve, shares, label, period):
    n = int(curve.reports.iloc[-1])
    total = int(curve.review_comments.iloc[-1])
    if not total:
        return figure("Concentration of review comments", "No review comments were recorded.",
                      label, period, "The share of comments is undefined when the total is zero.")
    halfway = int(curve.comment_percent.searchsorted(50))
    subtitle = (f"The {halfway:,} most discussed reports ({halfway / n:.2%}) "
                f"received {curve.comment_percent.iloc[halfway]:.2f}% of all {total:,} comments.")
    fig = figure("Concentration of review comments", subtitle, label, period,
                 "Rankings include reports with zero comments. Each cutoff is rounded to the nearest whole report.")
    ax = fig.add_axes([0.105, 0.225, 0.84, 0.47])
    style_axes(ax, "y")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 105)
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xticks(range(0, 101, 10))
    ax.set_yticks(range(0, 101, 20))
    ax.set_xlabel("Cumulative share of reports, most discussed first", labelpad=11)
    ax.set_ylabel("Cumulative share of comments", labelpad=11)
    ax.plot([0, 100], [0, 100], color=MUTED, ls=(0, (4, 4)), lw=1.4)
    ax.annotate("Equal distribution", (66, 66), xytext=(12, -12), textcoords="offset points",
                va="top", fontsize=11, color=MUTED)
    ax.plot(curve.report_percent, curve.comment_percent, color=TEAL, lw=3, zorder=3)
    ax.fill_between(curve.report_percent, curve.report_percent, curve.comment_percent,
                    color=TEAL, alpha=0.055)
    for row in shares.itertuples():
        x, y = row.report_percent, row.comment_percent
        ax.scatter(x, y, color=BLUE, s=75, edgecolor="white", linewidth=1.4, zorder=4)
        # The largest shares lie close to the left edge. Label each point in the gap
        # between the concentration curve and the equal-share diagonal.
        ax.annotate(f"Top {row.top_percent}%    {row.comment_percent:.2f}%", (x, y),
                    xytext=(12, -5), textcoords="offset points", va="center", weight="bold",
                    color=BLUE, size=11.5)
    plateau = int(curve.review_comments.searchsorted(total))
    if plateau < n * 0.85:
        x = curve.report_percent.iloc[plateau]
        ax.scatter(x, 100, color=TEAL, edgecolor="white", linewidth=1.4, s=62, zorder=4)
        ax.annotate(f"{x:.2f}% of reports received all comments", (x, 100), xytext=(9, -17),
                    textcoords="offset points", color=TEAL, size=11, weight="bold")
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
    groups = by_range(counts)
    curve, shares = concentration(counts)
    output_dir.mkdir(parents=True, exist_ok=True)
    for filename, table in [
        ("descriptive_statistics", stats), ("comment_ranges", groups),
        ("concentration", shares), ("cumulative_shares", curve),
    ]:
        table.to_csv(output_dir / f"{filename}.csv", index=False, float_format="%.12g")
    print(stats.drop(columns="dataset").to_string(index=False))
    print(shares.to_string(index=False))
    sns.set_theme(style="white", font="DejaVu Sans", rc={"axes.labelcolor": INK})
    for filename, fig in [
        ("review_histogram", histogram(counts, label, period)),
        ("feedback_histogram", histogram(positive, label, period, positive=True)),
        ("review_boxplot", box_plot(counts, positive, label, period)),
        ("comment_ranges", grouped_bars(groups, label, period)),
        ("comment_concentration", concentration_plot(curve, shares, label, period)),
    ]:
        fig.savefig(output_dir / f"{filename}.png", dpi=300)
        fig.savefig(output_dir / f"{filename}.svg")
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
