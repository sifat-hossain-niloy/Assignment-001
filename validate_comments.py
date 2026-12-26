"""Reproduce the independent holdout evaluation using the frozen labels and JSON.

Run python validate_comments.py from the workspace root. To compare a later
classifier, specify --output-dir with a new folder to preserve the baseline.
This script never generates manual labels or samples from newer downloads.
"""

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import classify_comments as classifier


HOLDOUT = Path("data/validation/unseen_100")
KEY = ("change_number", "source", "record_id")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write(path, rows, fields=None):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_sample(base, data):
    lock = json.loads((base / "reference_lock.json").read_text())
    meta = json.loads((base / "snapshot.json").read_text())
    checks = {**lock["checksums"], "eligible.csv": meta["eligible_sha256"],
              "sample.csv": meta["sample_sha256"]}
    for name, sha in checks.items():
        if digest(base / name) != sha:
            raise ValueError(f"Frozen input changed: {name}")
    pool, sample = read(base / "eligible.csv"), read(base / "sample.csv")
    draw = random.Random(meta["seed"]).sample(pool, meta["sample_size"])
    numbers = [r["change_number"] for r in pool]
    prior = {r["change_number"] for r in read(data / "analysis/first_200/analysis_dataset.csv")}
    if (draw != sample or len(pool) != meta["eligible"] or len(set(numbers)) != len(pool)
            or len(prior) != meta["excluded_first"] or prior.intersection(numbers)):
        raise ValueError("Invalid sample, duplicates or overlap with prior reports")
    for report in sample:
        n = report["change_number"]
        if digest(data / f"{n}.json") != meta["raw_sha256"][n]:
            raise ValueError(f"Holdout JSON changed: {n}")
    return meta, sample


def key(row):
    return tuple(str(row[field]) for field in KEY)


def outcome(manual, decision):
    if manual not in ("include", "exclude") or decision not in ("included", "excluded", "uncertain"):
        raise ValueError("Unexpected decision")
    positive = decision == "included"  # Matches the actual review_comment_count.
    return ("T" if positive == (manual == "include") else "F") + ("P" if positive else "N")


def metrics(name, rows):
    outcomes = Counter(r["outcome"] for r in rows)
    tp, fp, fn, tn = (outcomes[k] for k in ("TP", "FP", "FN", "TN"))
    return dict(scope=name, records=len(rows), TP=tp, FP=fp, FN=fn, TN=tn,
                uncertain=sum(r["decision"] == "uncertain" for r in rows),
                precision=tp / (tp + fp) if tp + fp else None,
                recall=tp / (tp + fn) if tp + fn else None,
                F1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None)


def compare(sample, reference, data):
    labels = {key(r): r for r in reference}
    if len(labels) != len(reference):
        raise ValueError("Duplicate manual label")
    comparisons, reports = [], []
    for report in sample:
        n = report["change_number"]
        doc = json.loads((data / f"{n}.json").read_text(encoding="utf-8"))
        if str(doc["detail"]["_number"]) != n:
            raise ValueError(f"Wrong report for {n}")
        predicted = list(classifier.classify_report(doc))
        group = []
        for row in predicted:
            label = labels.pop(key(row), None)
            if label is None:
                raise ValueError(f"Missing reference or duplicate prediction for {key(row)}")
            group.append(dict(
                **label, outcome=outcome(label["manual"], row["decision"]),
                decision=row["decision"], classifier_category=row["category"],
                classifier_reason=row["reason"], author_name=row["author_name"],
                display_name=row["display_name"], tag=row["tag"], project=row["project"],
                url=report["url"], clean_text=row["clean_text"], raw_text=row["raw_text"],
            ))
        result = metrics(n, group)
        actual = result["TP"] + result["FN"]
        counted = classifier.aggregate(predicted)["review_comment_count"]
        if counted != result["TP"] + result["FP"]:
            raise ValueError(f"Prediction count mismatch for {n}")
        comparisons.extend(group)
        reports.append(dict(**report, manual_count=actual, review_comment_count=counted,
                            difference=counted - actual, **{k: v for k, v in result.items() if k != "scope"}))
    if labels:
        raise ValueError(f"{len(labels)} records were never scored")
    return comparisons, reports


def evaluate(base, data, output):
    csv.field_size_limit(32 * 1024 * 1024)
    meta, sample = verify_sample(base, data)
    version = digest(Path(classifier.__file__))
    if version != meta["classifier_sha256"] and output.resolve() == (base / "baseline").resolve():
        raise ValueError("Classifier changed. Use a separate --output-dir to preserve the baseline.")
    rows, reports = compare(sample, read(base / "manual_reference.csv"), data)
    largest = sorted(reports, key=lambda r: -r["manual_count"])[:2]
    large = {r["change_number"] for r in largest}
    scores = [metrics("all_records", rows)]
    for source in ("message", "comment"):
        scores.append(metrics(source, [r for r in rows if r["source"] == source]))
    scores.append(metrics("outside_two_largest_by_manual_count",
                          [r for r in rows if r["change_number"] not in large]))
    scores.append(metrics("excluding_implementer_role_decisions",
                          [r for r in rows if r["manual_category"] != "implementer"]))
    scores.append(metrics("excluding_manual_boundary_cases",
                          [r for r in rows if r["boundary_case"] == "0"]))
    scores.append(metrics("excluding_uncertain_predictions",
                          [r for r in rows if r["decision"] != "uncertain"]))
    by_account = defaultdict(list)
    errors = Counter()
    for row in rows:
        if row["manual_category"] in {"CI report", "Declared review agent"}:
            by_account[row["author_id"]].append(row)
        if row["outcome"] in {"FP", "FN"}:
            errors[row["outcome"], row["manual_category"]] += 1
    accounts = []
    for author, items in by_account.items():
        counts = Counter(r["decision"] for r in items)
        accounts.append(dict(author_id=author, author_name=items[0]["author_name"],
                             display_name=items[0]["display_name"], records=len(items),
                             included=counts["included"], uncertain=counts["uncertain"],
                             excluded=counts["excluded"], known_id=int(author) in classifier.BOT_IDS,
                             example_change=items[0]["change_number"], example_record=items[0]["record_id"]))
    output.mkdir(parents=True, exist_ok=True)
    write(output / "metrics.csv", scores)
    write(output / "reports.csv", reports)
    write(output / "comparison.csv", rows)
    write(output / "automation.csv", sorted(accounts, key=lambda a: (-a["included"], -a["uncertain"])))
    write(output / "error_patterns.csv", [dict(outcome=k[0], manual_category=k[1], records=v)
          for k, v in errors.most_common()], fields=["outcome", "manual_category", "records"])
    for name, subset in [
        ("false_positives", [r for r in rows if r["outcome"] == "FP"]),
        ("false_negatives", [r for r in rows if r["outcome"] == "FN"]),
        ("uncertain", [r for r in rows if r["decision"] == "uncertain"]),
    ]:
        write(output / f"{name}.csv", subset, fields=list(rows[0]))
    (output / "classifier_sha256.txt").write_text(version + "\n")
    print(scores[0])
    print(f"Saved {len(reports)} report comparisons to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=HOLDOUT / "baseline")
    args = parser.parse_args()
    evaluate(HOLDOUT, Path("data"), args.output_dir)
