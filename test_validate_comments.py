import unittest

from validate_comments import compare, key, metrics, outcome


class HoldoutTests(unittest.TestCase):
    def test_uncertain_counts_as_non_inclusion(self):
        self.assertEqual(outcome("include", "uncertain"), "FN")
        self.assertEqual(outcome("exclude", "uncertain"), "TN")
        self.assertEqual(outcome("include", "excluded"), "FN")
        self.assertEqual(outcome("exclude", "included"), "FP")
        with self.assertRaises(ValueError):
            outcome("missing", "included")

    def test_scores_and_undefined_rates(self):
        rows = [dict(outcome=o, decision=d) for o, d in [
            ("TP", "included"), ("TP", "included"), ("FP", "included"),
            ("FN", "uncertain"), ("FN", "excluded"), ("TN", "excluded"),
        ]]
        result = metrics("example", rows)
        self.assertAlmostEqual(result["precision"], 2/3)
        self.assertEqual(result["recall"], 0.5)
        self.assertAlmostEqual(result["F1"], 4/7)
        self.assertEqual(result["uncertain"], 1)
        self.assertIsNone(metrics("no_positives", rows[-1:])["F1"])

    def test_identity_includes_change_and_source(self):
        row = dict(change_number="7", source="comment", record_id="abc")
        self.assertEqual(key(row), key(dict(row, change_number=7)))
        self.assertNotEqual(key(row), key(dict(row, source="message")))
        self.assertNotEqual(key(row), key(dict(row, change_number=8)))

    def test_duplicate_and_unmatched_records_fail(self):
        row = dict(change_number="7", source="comment", record_id="abc")
        with self.assertRaisesRegex(ValueError, "Duplicate manual label"):
            compare([], [row, row], None)
        with self.assertRaisesRegex(ValueError, "never scored"):
            compare([], [row], None)


if __name__ == "__main__":
    unittest.main()
