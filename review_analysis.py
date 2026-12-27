"""Shared rank analysis and group comparisons for written review feedback."""

import numpy as np
from matplotlib.cbook import boxplot_stats

from review_plots import INK, METRIC, MUTED, TEAL, comment_axis, plot_outliers, single_panel


PERMUTATIONS = 99_999
SEED = 202611


def spearman(reports, predictor, permutations=0):
    """Average tied ranks. Optionally shuffle the count ranks for a two-sided test."""
    n = len(reports)
    # Twice the centered midranks are integers, so tied test statistics compare exactly.
    x, y = (2 * reports[[predictor, METRIC]].rank(method="average") - (n + 1)).to_numpy(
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


def group_summary(reports, group_column, *, metric=METRIC):
    groups = reports.groupby(group_column, observed=False)[metric]
    result = groups.agg(reports="size", total_comments="sum", mean="mean", median="median",
                        with_feedback=lambda counts: (counts > 0).sum())
    result["feedback_percent"] = 100 * result["with_feedback"] / result["reports"]
    return result


def box_plot(reports, summary, label, period, *, title, unit, metric=METRIC, xlabel=None):
    fig, ax = single_panel(
        title,
        "Dark bars show medians, orange diamonds show means and circles show outliers.",
        label, period,
        "Boxes span the middle 50%. Whiskers reach the last values within 1.5 × IQR. Tied outliers are spread vertically.",
        left=0.21,
    )
    fig.subplots_adjust(right=0.755, top=0.655)
    labels = []
    for i, (name, row) in enumerate(summary.iterrows()):
        values = reports.loc[reports[summary.index.name] == name, metric]
        suffix = unit if name == "1" else unit + "s"
        group_label = f"{name} {suffix}" if unit else name.title()
        labels.append(f"{group_label}  (n = {len(values):,})")
        if values.empty:
            continue
        stats = boxplot_stats(values.to_numpy(), whis=1.5)[0]
        ax.bxp(
            [stats], positions=[i], orientation="horizontal", widths=0.52, manage_ticks=False,
            patch_artist=True, showmeans=True, showfliers=False,
            boxprops=dict(facecolor="#B9E3DE", edgecolor=TEAL, linewidth=1.6),
            whiskerprops=dict(color=TEAL, linewidth=1.6), capprops=dict(color=TEAL, linewidth=1.6),
            medianprops=dict(color=INK, linewidth=3.2),
            meanprops=dict(marker="D", markerfacecolor="#DB621B", markeredgecolor="white",
                           markersize=8, zorder=4),
        )
        plot_outliers(ax, stats["fliers"], i, TEAL, size=17)
        ax.text(1.35, i, f"{int(row.with_feedback):,} / {int(row.reports):,}   ({row.feedback_percent:.1f}%)",
                transform=ax.get_yaxis_transform(), color=INK, ha="right", va="center", size=11)
    ax.text(1.35, 1.025, "With feedback", transform=ax.transAxes, ha="right", color=MUTED,
            fontsize=11, weight="bold")
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.5, -0.6)
    comment_axis(ax, int(reports[metric].max()), label=xlabel or "Review comments per report")
    return fig
