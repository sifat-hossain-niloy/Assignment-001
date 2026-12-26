import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from analyze_h1 import LABELS, METRIC, SIZE, group_summary, load_data, spearman


class SizeAnalysisTests(unittest.TestCase):
    def dataset(self, sizes, counts):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "analysis_dataset.csv"
            pd.DataFrame({"change_number": range(len(sizes)), SIZE: sizes, METRIC: counts}
                         ).to_csv(path, index=False)
            return load_data(path)

    def test_ties_use_average_ranks_including_zeros(self):
        # Ranks are [1.5, 1.5, 3, 4] and [1.5, 3, 1.5, 4].
        reports = self.dataset([1, 1, 2, 3], [0, 1, 0, 2])
        result = spearman(reports, 999)
        self.assertAlmostEqual(result[0], 0.5)
        self.assertEqual(result, spearman(reports, 999))

    def test_two_sided_test_includes_equal_magnitudes(self):
        # With two reports every permutation gives either +1 or -1.
        rho, p = spearman(self.dataset([10, 20], [1, 0]), 15)
        self.assertAlmostEqual(rho, -1)
        self.assertEqual(p, 1)

    def test_group_boundaries_and_feedback(self):
        reports = self.dataset([0, 9, 10, 49, 50, 99, 100, 199, 200, 9000],
                               [0, 3, 1, 2, 0, 0, 0, 1, 2, 0])
        self.assertEqual(list(reports.size_group), [name for name in LABELS for _ in range(2)])
        summary = group_summary(reports)
        self.assertEqual(summary.reports.tolist(), [2] * 5)
        self.assertEqual(summary.feedback_percent.tolist(), [50, 100, 0, 50, 50])
        self.assertEqual(summary.iloc[0]["mean"], 1.5)
        self.assertEqual(summary.iloc[0]["median"], 1.5)

    def test_undefined_values_are_distinct_from_zero(self):
        reports = self.dataset([1, 2, 3], [0, 0, 0])
        self.assertTrue(np.isnan(spearman(reports, 99)).all())
        summary = group_summary(reports)
        self.assertEqual(summary.feedback_percent.iloc[0], 0)
        self.assertTrue(np.isnan(summary.feedback_percent.iloc[1]))

    def test_invalid_sizes_are_rejected(self):
        for bad in (None, -1, 0.5):
            with self.subTest(size=bad), self.assertRaises(ValueError):
                self.dataset([2, bad], [0, 2])


if __name__ == "__main__":
    unittest.main()
