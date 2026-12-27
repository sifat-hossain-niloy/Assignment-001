"""Shared input validation and plotting helpers for OpenDev review figures."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
import seaborn as sns


METRIC = "review_comment_count"
INK, MUTED, GRID = "#172E45", "#506579", "#DDE6EA"
BLUE, TEAL = "#38649A", "#007D76"
LOG_THRESHOLD = 20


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


def dataset_label(path, count):
    folder = path.parent.name
    if folder == f"first_{count}":
        return f"Sample  /  First {count:,} reports by closure time"
    if folder == "all":
        return f"Full dataset  /  {count:,} reports"
    return f"Sample  /  {count:,} reports"


def figure(title, subtitle, label, period, note, *, size=(12.6, 7.3)):
    """Consistent print layout, with room for the chart between header and footer."""
    fig = plt.figure(figsize=size, facecolor="white")
    fig.text(0.055, 0.93, "OPENDEV GERRIT" + period, color=TEAL, size=10.5, weight="bold")
    fig.text(0.945, 0.93, label.upper(), color=MUTED, size=10.5, weight="bold", ha="right")
    fig.text(0.055, 0.835, title, size=23, color=INK, weight="bold")
    fig.text(0.055, 0.776, subtitle, size=12.5, color=MUTED)
    fig.add_artist(plt.Line2D([0.055, 0.945], [0.085, 0.085], color=GRID, lw=1))
    fig.text(0.055, 0.042, note, color=MUTED, size=10.5)
    return fig


def style_axes(ax, grid):
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK, labelsize=10.5, length=0, pad=7)
    ax.grid(axis=grid, color=GRID, lw=0.85)
    sns.despine(ax=ax, left=True, bottom=True)


def single_panel(title, subtitle, label, period, note, *, left=0.09, grid="x"):
    """Build a figure with one adjustable subplot for a hypothesis chart."""
    fig = figure(title, subtitle, label, period, note)
    fig.subplots_adjust(left=left, right=0.95, top=0.69, bottom=0.22)
    ax = fig.add_subplot()
    style_axes(ax, grid)
    return fig, ax


def comment_axis(ax, peak, *, axis="x", label="Review comments per report"):
    """Scale the display only. All data coordinates and statistics stay in comment units."""
    horizontal = axis == "x"
    if axis not in ("x", "y"):
        raise ValueError("Comment axis must be x or y")
    set_scale = ax.set_xscale if horizontal else ax.set_yscale
    set_ticks = ax.set_xticks if horizontal else ax.set_yticks
    set_limits = ax.set_xlim if horizontal else ax.set_ylim
    set_label = ax.set_xlabel if horizontal else ax.set_ylabel
    if peak > LOG_THRESHOLD:
        set_scale("function", functions=(np.log1p, np.expm1))
        ticks = (0, 1, 2, 3, 5, 10, 20, 40, 80, 150, 250, 500, 1000)
        set_ticks([v for v in ticks if v <= peak * 1.12 and (horizontal or v != 3)])
        # Reserve more space for the largest bubbles on the scatter plots.
        if horizontal:
            set_limits(-0.09, peak * 1.18)
        else:
            set_limits(-0.35, peak * 1.55)
        label += "  ·  log scale of count + 1" if horizontal else "\nlog scale of count + 1"
    elif horizontal:
        set_ticks(range(peak + 1))
        set_limits(-0.45, peak + 0.55)
    else:
        ticks = MaxNLocator(nbins=9, integer=True).tick_values(0, max(1, peak))
        set_ticks([v for v in ticks if 0 <= v <= peak])
        margin = max(0.8, peak * 0.1)
        set_limits(-margin, peak + margin)
    set_label(label, labelpad=12, color=INK)


def plot_outliers(ax, fliers, position, color, *, size=22):
    """Spread ties vertically within a row, preserving each observation's x coordinate."""
    outliers, freq = np.unique(fliers, return_counts=True)
    if len(outliers):
        offsets = np.concatenate([np.linspace(-1, 1, k) * min(0.31, (k - 1) * 0.032)
                                  for k in freq])
        ax.scatter(np.repeat(outliers, freq), position + offsets, color=color, s=size, alpha=0.67,
                   linewidths=0, zorder=3)
