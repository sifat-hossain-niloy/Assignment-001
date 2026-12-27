"""Render the hypothesis charts with synthetic inputs, independently of saved results."""

import unittest

import numpy as np
import pandas as pd

import analyze_h1 as h1
import analyze_h2 as h2
import analyze_h3 as h3
import matplotlib.pyplot as plt
from review_analysis import box_plot, group_summary
from review_plots import METRIC


class HypothesisPlotTests(unittest.TestCase):
    def render(self, fig):
        self.addCleanup(plt.close, fig)
        fig.canvas.draw()
        self.assertEqual(len(fig.axes), 1)
        ax = fig.axes[0]
        renderer = fig.canvas.get_renderer()
        for labels in (ax.get_xticklabels(), ax.get_yticklabels()):
            bounds = [t.get_window_extent(renderer) for t in labels]
            for first, second in zip(bounds, bounds[1:]):
                self.assertFalse(first.overlaps(second))
        return ax

    def test_scatter_plots_keep_zero_and_large_counts(self):
        reports = pd.DataFrame({
            h1.SIZE: [0, 1, 3, 100, 225162], h2.PATCHES: [1, 1, 2, 3, 72],
            METRIC: [0, 0, 1, 10, 241],
        })
        for module in (h1, h2):
            with self.subTest(module=module.__name__):
                ax = self.render(module.scatter_plot(reports, 0, "Test", ""))
                self.assertIn("log", ax.get_ylabel())
                self.assertIn(0, ax.get_yticks())
                self.assertLess(ax.get_ylim()[0], 0)
                self.assertGreater(ax.get_ylim()[1], 241)
                points = np.vstack([c.get_offsets() for c in ax.collections])
                self.assertEqual(set(points[:, 1]), {0, 1, 10, 241})
                self.assertTrue(np.isfinite(ax.transData.transform(points)).all())

    def test_small_scatter_plots_remain_linear_on_comment_axis(self):
        reports = pd.DataFrame({h1.SIZE: [1, 3, 4], h2.PATCHES: [1, 2, 3], METRIC: [0, 1, 14]})
        for module in (h1, h2):
            with self.subTest(module=module.__name__):
                ax = self.render(module.scatter_plot(reports, 0, "Test", ""))
                self.assertEqual(ax.get_yscale(), "linear")

    def test_group_boxes_keep_tied_outliers_and_untransformed_means(self):
        values = [0] * 20 + [1] * 10 + [241, 241]
        reports = pd.DataFrame({METRIC: values, "size_group": "200+", h2.GROUP: "5+",
                                h3.CI: "FAILED", h3.POST: values[:-1] + [173]})
        for column, metric in (("size_group", METRIC), (h2.GROUP, METRIC), (h3.CI, h3.POST)):
            with self.subTest(group=column):
                summary = group_summary(reports, column, metric=metric)
                fig = box_plot(reports, summary, "Test", "", title="Test", unit="",
                               metric=metric, xlabel="Post-CI reviews" if metric == h3.POST else None)
                ax = self.render(fig)
                self.assertIn("log", ax.get_xlabel())
                self.assertIn(0, ax.get_xticks())
                self.assertGreater(ax.get_xlim()[1], 241)
                dots = ax.collections[0].get_offsets()
                self.assertEqual(sorted(dots[:, 0]), sorted(reports[metric].tail(2)))
                if metric == METRIC:
                    self.assertNotEqual(dots[0, 1], dots[1, 1])
                else:
                    self.assertIn("Post-CI", ax.get_xlabel())
                means = [line.get_xdata()[0] for line in ax.lines if line.get_marker() == "D"]
                self.assertEqual(means, [reports[metric].mean()])

    def test_timing_and_ci_rate_panels_keep_their_own_units(self):
        timing = pd.DataFrame({h2.PATCHES: [2, 3], "first_review_timing": ["before_second", "unknown"]})
        timing_ax = self.render(h2.timing_plot(timing, "Test", ""))
        self.assertEqual(timing_ax.get_xlabel(), "Number of reports")
        summary = pd.DataFrame({
            "reports": [1800, 2400], "with_feedback": [900, 1200],
            "feedback_percent": [50, 50], "feedback_percent_low95": [47, 48],
            "feedback_percent_high95": [53, 52],
        }, index=h3.GROUPS)
        rate_ax = self.render(h3.rate_plot(summary, "Test", "", 2))
        self.assertTrue(all("%" in label.get_text() for label in rate_ax.get_xticklabels()))


if __name__ == "__main__":
    unittest.main()
