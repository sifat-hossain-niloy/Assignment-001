"""Regression checks for review distributions, range boundaries and cumulative shares."""

import unittest

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from visualize_comments import box_plot, by_range, concentration, histogram, summarize


class DistributionTests(unittest.TestCase):
    def test_ranges_cover_boundaries_and_the_entire_open_tail(self):
        counts = pd.Series([0, 1, 2, 3, 4, 5, 9, 10, 19, 20, 49, 50, 99, 100, 241, 900])
        result = by_range(counts)
        self.assertEqual(result.reports.tolist(), [1, 1, 1, 2, 2, 2, 2, 2, 3])
        self.assertEqual(result.review_comments.tolist(), [0, 1, 2, 7, 14, 29, 69, 149, 1241])
        self.assertAlmostEqual(result.report_percent.sum(), 100)
        self.assertAlmostEqual(result.comment_percent.sum(), 100)

    def test_concentration_ranks_all_reports_and_splits_ties_at_nearest_rank(self):
        counts = pd.Series([0] * 89 + [4] * 13 + [20, 10, 30])
        curve, shares = concentration(counts)
        self.assertEqual(shares.top_percent.tolist(), [1, 5, 10])
        self.assertEqual(shares.reports.tolist(), [1, 5, 11])
        self.assertEqual(shares.review_comments.tolist(), [30, 68, 92])
        self.assertAlmostEqual(shares.comment_percent.iloc[-1], 92 / 112 * 100)
        self.assertEqual(curve.review_comments.iloc[0], 0)
        self.assertTrue(curve.comment_percent.is_monotonic_increasing)
        self.assertTrue((curve.comment_percent.iloc[16:] == 100).all())
        self.assertEqual(curve.report_percent.iloc[-1], 100)

    def test_empty_ranges_and_no_comments(self):
        counts = pd.Series([0, 0, 0])
        self.assertEqual(by_range(counts).reports.tolist(), [3] + [0] * 8)
        curve, shares = concentration(counts)
        self.assertTrue(curve.comment_percent.isna().all())
        self.assertTrue(shares.comment_percent.isna().all())
        self.assertIsNone(summarize(counts[counts > 0])["zero_percent"])

    def test_percentiles_are_linear_and_std_uses_n_minus_one(self):
        result = summarize(pd.Series([0, 0, 1, 2, 12]))
        self.assertAlmostEqual(result["p90"], 8)
        self.assertAlmostEqual(result["p95"], 10)
        self.assertAlmostEqual(result["p99"], 11.6)
        self.assertAlmostEqual(result["sample_std_dev"], np.sqrt(26))

    def test_histograms_keep_all_observations(self):
        counts = pd.Series([0, 1, 3, 9, 10, 10, 19, 20, 40, 173, 241])
        for positive in (False, True):
            values = counts[counts > 0] if positive else counts
            fig = histogram(values, "Test", "", positive=positive)
            self.addCleanup(plt.close, fig)
            frequencies = [sum(bar.get_height() for bar in ax.patches) for ax in fig.axes]
            self.assertEqual(frequencies, [3 if positive else 4, 3, 4])
            self.assertGreater(fig.axes[-1].get_xlim()[1], 241)

    def test_box_plot_keeps_every_repeated_outlier_at_its_true_count(self):
        counts = pd.Series([0] * 20 + [1] * 12 + [30, 30, 241])
        fig = box_plot(counts, counts[counts > 0], "Test", "")
        self.addCleanup(plt.close, fig)
        points = fig.axes[0].collections
        self.assertEqual(len(points), 2)
        for series in points:
            self.assertEqual(series.get_offsets()[:, 0].tolist(), [30, 30, 241])


if __name__ == "__main__":
    unittest.main()
