import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analyze_h2 import (
    GROUP, LABELS, METRIC, PATCHES, UPLOAD, WIP, event_type,
    group_summary, load_data, spearman, timing_summary, trace,
)


def event(kind, ps, time, tag="", text=""):
    return dict(event=kind, patch_set=ps, timestamp_utc=time, tag=tag, text=text)


def history(events, patches, reviews):
    return trace({"change_number": 71, PATCHES: patches, METRIC: reviews}, events)


class PatchSetAnalysisTests(unittest.TestCase):
    def test_group_boundaries_and_rank_calculation(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "analysis_dataset.csv"
            df = pd.DataFrame({"change_number": range(6), PATCHES: [1, 2, 3, 4, 5, 11],
                               METRIC: [0, 0, 1, 3, 2, 0]})
            df.to_csv(path, index=False)
            reports = load_data(path)
            self.assertEqual(reports[GROUP].tolist(), ["1", "2", "3–4", "3–4", "5+", "5+"])
            summary = group_summary(reports, GROUP)
            self.assertEqual(tuple(summary.index), LABELS)
            self.assertEqual(summary.feedback_percent.tolist(), [0, 0, 100, 50])
            self.assertEqual(summary["median"].tolist(), [0, 0, 2, 1])
            rho, _ = spearman(reports, PATCHES)
            self.assertAlmostEqual(rho, df[PATCHES].rank().corr(df[METRIC].rank()))
            df.loc[0, PATCHES] = 0
            df.to_csv(path, index=False)
            with self.assertRaises(ValueError):
                load_data(path)

    def test_upload_recognition(self):
        row = dict(decision="excluded", category="system", source="message",
                   clean_text="Published edit on patch set 1.", tag="")
        for tag in ("", UPLOAD, WIP):
            self.assertEqual(event_type(dict(row, tag=tag)), "upload")
        self.assertIsNone(event_type(dict(row, clean_text="Set Ready For Review")))
        self.assertIsNone(event_type(dict(row, category="vote")))
        self.assertIsNone(event_type(dict(row, source="comment")))
        self.assertEqual(event_type(dict(row, category="author")), "author")
        for source in ("comment", "message"):
            self.assertEqual(event_type(dict(row, decision="included", source=source)), "review")

    def test_late_comment_on_an_older_patch_set(self):
        review = event("review", 1, 4)
        events = [review, event("upload", 2, 3, WIP), event("upload", 1, 1), event("author", 1, 2)]
        result = history(events, 2, 1)
        self.assertEqual(result["first_review_timing"], "after_final")
        self.assertEqual(result["wip_revisions"], 1)
        self.assertEqual(result["revisions_without_prior_feedback"], 1)
        self.assertEqual(review["latest_patch_set_when_posted"], 2)
        self.assertEqual(result["reviews_targeting_older_patch_sets"], 1)

    def test_each_comment_counts_in_only_one_interval(self):
        events = [event("upload", 1, 1), event("review", 1, 2), event("review", 1, 2),
                  event("upload", 2, 3), event("author", 1, 4),
                  event("upload", 3, 5, text="Patch Set 2 was rebased")]
        result = history(events, 3, 2)
        self.assertEqual(result["first_review_timing"], "before_second")
        self.assertEqual(result["revisions_with_new_feedback"], 1)
        self.assertEqual(result["revisions_with_earlier_feedback_only"], 1)
        self.assertEqual(events[3]["new_reviews_since_previous_upload"], 2)
        self.assertEqual(events[5]["new_reviews_since_previous_upload"], 0)
        self.assertEqual(result["rebase_notices"], 1)

    def test_mixed_sequence_and_zero_feedback(self):
        events = [event("upload", 1, 1), event("upload", 2, 3), event("upload", 3, 5)]
        self.assertEqual(history(events[:1], 1, 0)["first_review_timing"], "single_patch_set")
        self.assertEqual(history(events, 3, 0)["first_review_timing"], "no_feedback")
        result = history(events + [event("review", 2, 4)], 3, 1)
        self.assertEqual(result["first_review_timing"], "between_second_and_final")
        self.assertEqual(result["revisions_with_new_feedback"], 1)
        self.assertEqual(result["revisions_without_prior_feedback"], 1)

    def test_unclear_order_and_mismatched_counts(self):
        first, second = event("upload", 1, 1), event("upload", 2, 3)
        for events, count in [([first], 0), ([first, second, second], 0),
                              ([first, event("upload", 2, 1)], 0),
                              ([first, second, event("review", 1, 3)], 1),
                              ([first, second, event("review", 2, 2)], 1)]:
            result = history(events, 2, count)
            self.assertEqual(result["first_review_timing"], "unknown")
            self.assertTrue(result["timing_issue"])
            self.assertNotIn("revisions_with_new_feedback", result)
        with self.assertRaisesRegex(ValueError, "Review count mismatch"):
            history([first, second], 2, 1)

    def test_timing_denominators_exclude_single_and_unclear_histories(self):
        first = event("upload", 1, 1)
        rows = [history([first], 1, 0), history([first], 3, 0),
                history([first, event("upload", 2, 3), event("upload", 3, 5)], 3, 0)]
        summary = timing_summary(pd.DataFrame(rows))
        self.assertEqual(summary.groupby("unit")["count"].sum().to_dict(), {"report": 1, "revision": 2})
        self.assertEqual(summary.groupby("unit").percent.sum().tolist(), [100, 100])


if __name__ == "__main__":
    unittest.main()
