"""Read-only checks on the November export. Write audit tables beside the full CSVs."""

import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path

import pandas as pd

from list_changes import closed_at


DATA = Path("data")
FULL = DATA / "analysis/all"
AUDIT = FULL / "audit"
KEY = ("change_number", "source", "record_id")
DECISIONS = ("included", "excluded", "uncertain")
POST_FIELDS = (*KEY, "project", "timestamp_utc", "author_id", "author_name", "patch_set",
               "file_path", "line", "decision", "category", "reason", "raw_text")
CATEGORY_FIELDS = {
    "bot": "bot_comment_count", "system": "system_event_count", "review": "review_comment_count",
    "author": "author_comment_count", "vote": "vote_only_count",
}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def write(name, rows, fields=None):
    with (AUDIT / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def key(row):
    return tuple(row[k] for k in KEY)


def reason_group(reason):
    if reason.startswith("Uploader of PS"):
        return "Uploader role or mixed implementation and feedback"
    if reason.startswith(("Possible repeated post", "Possible rapid reformatted repost",
                          "Same author and text")):
        return "Possible repeated or cross-posted text"
    return reason


def raw_key(number, source, item):
    return (number, source, item["id"], item.get("date") or item.get("updated"),
            str((item.get("author") or {}).get("_account_id", "")), item["message"])


def describe(name, reports):
    reviews = [int(r["review_comment_count"]) for r in reports]
    positive = [v for v in reviews if v]
    return dict(group=name, reports=len(reviews), projects=len({r["project"] for r in reports}),
                messages=sum(int(r["raw_message_count"]) for r in reports),
                comments=sum(int(r["raw_comment_count"]) for r in reports),
                counted=sum(reviews), uncertain=sum(int(r["uncertain_count"]) for r in reports),
                zero=len(reviews) - len(positive), zero_pct=100 * reviews.count(0) / len(reviews),
                mean=statistics.mean(reviews), median=statistics.median(reviews), maximum=max(reviews),
                mean_with_feedback=statistics.mean(positive) if positive else None)


def run():
    csv.field_size_limit(32 * 1024 * 1024)
    AUDIT.mkdir(exist_ok=True)
    manifest = list(read(DATA / "closed_changes_2026_11.csv"))
    counts = list(read(FULL / "report_counts.csv"))
    reports = list(read(FULL / "analysis_dataset.csv"))
    sample = list(read(DATA / "analysis/first_200/analysis_dataset.csv"))
    numbers = [r["change_number"] for r in manifest]
    check(len(numbers) == len(set(numbers)) == len(reports) == len(counts), "Report coverage")
    check(set(numbers) == {p.stem for p in DATA.glob("*.json")}, "Reports and JSONs differ")
    posts = read(FULL / "classified_comments.csv")
    review_ids = {key(r) for r in read(DATA / "analysis/first_200/classified_comments.csv")
                  if r["decision"] == "included"}
    check(numbers[:len(sample)] == [r["change_number"] for r in sample], "Sample IDs differ")
    sample_ids = set(numbers[:len(sample)])
    seen, sources, categories, totals = set(), Counter(), Counter(), Counter()
    uncertain, late, legacy, notes = [], [], [], []
    reasons, affected = Counter(), defaultdict(set)
    missing, ids, triplets = Counter(), Counter(), Counter()
    for base, row, rep in zip(manifest, counts, reports):
        n = base["change_number"]
        check(base.items() <= row.items() and row.items() <= rep.items(), f"Join failed for {n}")
        detail_doc = json.loads((DATA / f"{n}.json").read_text(encoding="utf-8"))
        info = detail_doc["detail"]
        messages = info["messages"]
        comments = [c for items in detail_doc["comments"].values() for c in items]
        ids[info["change_id"]] += 1
        triplets[info["id"]] += 1
        check(str(info["_number"]) == n and all(info[k] == rep[k] for k in
              ("project", "status", "subject", "branch")), f"Metadata mismatch {n}")
        check(rep["status"] in ("MERGED", "ABANDONED") and closed_at(info) == rep["closed_utc"]
              and info["created"] == rep["created_utc"] and info["updated"] == rep["updated_utc"],
              f"Closure or metadata timestamp mismatch {n}")
        created, closed, updated = (pd.Timestamp(rep[k], tz="UTC")
                                    for k in ("created_utc", "closed_utc", "updated_utc"))
        check(created <= closed <= updated and (closed.year, closed.month) == (2026, 11),
              f"Date ordering or cohort mismatch {n}")
        check(round((closed - created) / pd.Timedelta(hours=1), 6) == float(rep["review_duration_hours"]),
              f"Duration mismatch {n}")
        check(len(messages) == int(row["raw_message_count"]) and
              len(comments) == int(row["raw_comment_count"]) == info.get("total_comment_count", 0),
              f"Raw totals disagree for {n}")
        if "messages" in detail_doc:
            check(detail_doc["messages"] == messages, f"Legacy copy disagrees for {n}")
            totals["legacy_message_copy"] += 1
        raw = Counter(raw_key(n, "message", m) for m in messages)
        raw.update(raw_key(n, "comment", c) for c in comments)
        group = list(islice(posts, len(messages) + len(comments)))
        check(raw == Counter((*key(r), r["timestamp_utc"], r["author_id"], r["raw_text"])
                             for r in group), f"Record identity, date or text mismatch {n}")
        included = []
        group_categories = Counter(r["category"] for r in group)
        for category in (*CATEGORY_FIELDS, "implementer", "acknowledgement", "summary",
                         "operational", "metadata", "duplicate", "empty", "uncertain"):
            field = CATEGORY_FIELDS.get(category, f"{category}_count")
            check(group_categories[category] == int(row[field]), f"Wrong {field} for {n}")
        observed = set()
        comment_ids = {item["id"] for item in comments}
        message_ids = {item["id"] for item in messages}
        check(all(c.get("change_message_id") in message_ids for c in comments), f"Unknown submission {n}")
        for r in group:
            check(key(r) not in seen and all(r[k] for k in (*KEY, "timestamp_utc", "author_id",
                  "owner_id", "patch_set", "raw_text")), f"Duplicate or incomplete record {key(r)}")
            seen.add(key(r))
            stamp = pd.Timestamp(r["timestamp_utc"], tz="UTC")
            check(created <= stamp <= updated, f"Post outside creation and update times {key(r)}")
            observed.add(int(r["patch_set"]))
            decision = r["decision"]
            check(decision in DECISIONS, f"Unexpected decision {key(r)}")
            sources[r["source"], decision] += 1
            categories[r["category"], r["source"]] += 1
            totals["raw_after_close"] += stamp > closed
            if n in sample_ids:
                check((key(r) in review_ids) == (decision == "included"), f"Sample review changed {key(r)}")
                review_ids.discard(key(r))
            if decision == "included":
                included.append(stamp)
                if stamp > closed:
                    late.append(dict(**r, closed_utc=rep["closed_utc"], status=rep["status"]))
            elif decision == "uncertain":
                reason = reason_group(r["reason"])
                reasons[reason] += 1
                affected[reason].add(n)
                uncertain.append(dict(**r, reason_group=reason))
        check(len(included) == int(row["review_comment_count"]) ==
              int(row["inline_comment_count"]) + int(row["general_comment_count"]),
              f"Review count mismatch {n}")
        check(int(rep["insertions"]) == info["insertions"] and int(rep["deletions"]) == info["deletions"]
              and int(rep["total_lines_changed"]) == info["insertions"] + info["deletions"]
              and int(rep["latest_patch_set_number"]) == info["current_revision_number"]
              and observed == set(range(1, info["current_revision_number"] + 1)), f"Size or revision mismatch {n}")
        missing.update(k for k, value in rep.items() if value == "")
        blocks = []
        for msg in messages:
            if (msg.get("author") or {}).get("_account_id") != 22348 or msg.get("_revision_number") != 1:
                continue
            match = re.search(r"^Build (succeeded|failed) \(check pipeline\)", msg["message"], re.M | re.I)
            if not match:
                continue
            if msg.get("tag") == "autogenerated:zuul:check":
                blocks.append(msg)
            else:
                legacy.append(dict(change_number=n, status=rep["status"], timestamp_utc=msg["date"],
                                   record_id=msg["id"], tag=msg.get("tag", ""), result_text=match[0],
                                   recorded_result=rep["initial_ci_result"], url=rep["url"]))
        check(len(blocks) == int(rep["ps1_check_result_count"]), f"PS1 build count mismatch {n}")
        ci_fields = ("initial_ci_timestamp_utc", "initial_ci_message_id", "hours_to_initial_ci",
                     "post_ci_review_comment_count")
        if rep["initial_ci_result"] == "MISSING":
            check(not blocks and rep["initial_ci_missing_reason"] and not any(rep[k] for k in ci_fields),
                  f"Missing CI fields {n}")
        else:
            first = min(blocks, key=lambda msg: msg["date"])
            ci_time = pd.Timestamp(first["date"], tz="UTC")
            check(not rep["initial_ci_missing_reason"] and first["id"] == rep["initial_ci_message_id"]
                  and first["date"] == rep["initial_ci_timestamp_utc"] and created <= ci_time <= closed
                  and rep["initial_ci_result"] == ("PASSED" if "Build succeeded (check pipeline)"
                                                   in first["message"] else "FAILED")
                  and round((ci_time - created) / pd.Timedelta(hours=1), 6) == float(rep["hours_to_initial_ci"])
                  and int(rep["post_ci_review_comment_count"]) == sum(t > ci_time for t in included),
                  f"Initial CI or post-CI count mismatch {n}")
        after = sum(t > closed for t in included)
        check(rep["data_quality_flags"] == ("review_outside_lifetime" if after else ""),
              f"Unexpected quality flags {n}")
        totals["only_after_closure"] += bool(included) and after == len(included)
        totals["last_update_in_december_or_later"] += rep["updated_utc"] >= "2026-12-01"
        totals["missing_direct_parent"] += sum(c.get("in_reply_to") is not None and
                                               c["in_reply_to"] not in comment_ids for c in comments)
        totals["missing_thread_root"] += sum(not r["thread_root_id"] for r in group)
        notes.append(dict(change_number=n, status=rep["status"], project=rep["project"],
                          review_count=len(included), reviews_after_close=after,
                          uncertain=int(row["uncertain_count"]), zero_diff=int(rep["total_lines_changed"] == "0"),
                          ci_missing_reason=rep["initial_ci_missing_reason"], url=rep["url"]))
    check(next(posts, None) is None and max(triplets.values()) == 1, "Extra rows or duplicate Gerrit IDs")
    check(not review_ids, "Some earlier sample reviews were absent")
    totals.update(reports=len(reports), raw_records=len(seen), reused_change_ids=sum(v > 1 for v in ids.values()),
                  reports_with_reused_change_ids=sum(v for v in ids.values() if v > 1),
                  zero_reviews=sum(r["review_count"] == 0 for r in notes),
                  zero_lines=sum(r["zero_diff"] for r in notes), reports_with_uncertain=sum(r["uncertain"] > 0 for r in notes),
                  reports_with_late_reviews=sum(r["reviews_after_close"] > 0 for r in notes),
                  late_reviews=len(late), untagged_ci_reports=len({r["change_number"] for r in legacy}))
    write("checks.csv", [totals])
    write("sample_comparison.csv", [describe("first_200", sample), describe("all", reports)])
    write("report_audit.csv", notes)
    write("missing_values.csv", [dict(field=k, blank_rows=missing[k]) for k in reports[0]])
    write("decisions.csv", [dict(source=s, **{k: sources[s, k] for k in DECISIONS})
                            for s in ("message", "comment")])
    write("categories.csv", [dict(category=k, messages=categories[k, "message"],
          comments=categories[k, "comment"], total=categories[k, "message"] + categories[k, "comment"])
          for k in sorted({category for category, source in categories})])
    write("uncertain_patterns.csv", [dict(reason=k, records=v, reports=len(affected[k]))
                                     for k, v in reasons.most_common()])
    write("uncertain.csv", uncertain, ("reason_group", *POST_FIELDS))
    write("post_closure_reviews.csv", late, ("status", "closed_utc", *POST_FIELDS))
    write("legacy_ci_messages.csv", legacy, ("change_number", "status", "timestamp_utc", "record_id",
                                            "tag", "result_text", "recorded_result", "url"))
    write("top_10.csv", sorted(reports, key=lambda r: (-int(r["review_comment_count"]),
                                                      int(r["change_number"])))[:10])
    print("Checks passed.", dict(totals))


if __name__ == "__main__":
    run()
