"""Snapshot, label and replay the second 100-report OpenDev holdout.

Run from the repository root. Only 'score' imports the frozen classifier.
The AI-assisted judgments in manual_reference.csv are inputs to the replay.
"""

import argparse
import csv
import hashlib
import json
import math
import platform
import random
import sys
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median


DATA = Path("data")
BASE = DATA / "validation/final_100"
FROZEN = BASE / "frozen"
MANIFEST = DATA / "closed_changes_2026_11.csv"
FIRST = DATA / "analysis/first_200/analysis_dataset.csv"
PREVIOUS = DATA / "validation/unseen_100/sample.csv"
LOCK = BASE / "reference_lock.json"
KEY = ("change_number", "source", "record_id")
LABEL_FIELDS = (*KEY, "record_no", "timestamp_utc", "author_id", "patch_set", "file", "line")
csv.field_size_limit(32 * 1024 * 1024)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_json(path, data):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def numbers(rows):
    return [r["change_number"] for r in rows]


def draw():
    config = load(BASE / "freeze.json")
    require(sha(FROZEN / "classify_comments.py") == config["classifier_sha256"]
            and sha(FROZEN / "validate_comments.py") == config["evaluator_sha256"],
            "Frozen classifier or scoring code changed")
    manifest = read(MANIFEST)
    ids = numbers(manifest)
    first, previous = numbers(read(FIRST)), numbers(read(PREVIOUS))
    require(len(ids) == len(set(ids)) == 4202, "Unexpected or duplicate manifest records")
    require(len(first) == 200 and set(first) == set(ids[:200]), "First 200 do not match")
    exclusions = set(first + previous)
    require(len(previous) == 100 and len(exclusions) == 300 and exclusions <= set(ids),
            "Previous samples have missing, duplicate or overlapping IDs")
    eligible = [r for r in manifest if r["change_number"] not in exclusions]
    sample = random.Random(config["seed"]).sample(eligible, config["sample_size"])
    require(len(sample) == len(set(numbers(sample))) == 100 and
            not set(numbers(sample)) & exclusions, "Invalid sample")
    return config, manifest, eligible, sample


def raw_document(number):
    doc = load(DATA / f"{number}.json")
    detail = doc["detail"]
    require(str(detail["_number"]) == number and isinstance(detail["messages"], list)
            and isinstance(doc["comments"], dict)
            and all(isinstance(items, list) for items in doc["comments"].values()),
            f"Incomplete or mismatched download for {number}")
    return detail, doc["comments"]


def raw_records(sample):
    """Read original fields once per Gerrit posting. No cleaning or decisions."""
    rows = []
    for n in numbers(sample):
        detail, comments = raw_document(n)
        entries = [("message", "", m) for m in detail["messages"]]
        entries.extend(("comment", path, c) for path, items in comments.items() for c in items)
        for source, path, item in entries:
            account = item.get("author") or {}
            rows.append(dict(
                change_number=n, source=source, record_id=item["id"], record_no=len(rows) + 1,
                timestamp_utc=item.get("date") or item.get("updated", ""),
                author_id=account.get("_account_id", ""), author_name=account.get("name", ""),
                display_name=account.get("display_name", ""), username=account.get("username", ""),
                author_tags=" ".join(account.get("tags", [])), owner_id=detail["owner"]["_account_id"],
                tag=item.get("tag", ""), file=path, line=item.get("line", ""),
                patch_set=item.get("patch_set", item.get("_revision_number", "")),
                reply=item.get("in_reply_to", ""), parent=item.get("change_message_id", ""),
                text=item.get("message", ""),
            ))
    require(len({tuple(row[k] for k in KEY) for row in rows}) == len(rows), "Duplicate raw keys")
    return rows


def prepare():
    require(not (BASE / "snapshot.json").exists() and not LOCK.exists(), "Already sampled")
    config, manifest, eligible, sample = draw()
    # Only structural integrity checks on the population. No predictions or feature extraction.
    for n in numbers(manifest):
        raw_document(n)
    write(BASE / "eligible.csv", eligible)
    write(BASE / "sample.csv", sample)
    rows = raw_records(sample)
    write(BASE / "raw_records.csv", rows)
    snapshot = dict(
        **config, snapshot_utc=datetime.now(UTC).isoformat(), python=platform.python_version(),
        method="random.Random(seed).sample(eligible_rows, sample_size) in original CSV order",
        manifest_records=len(manifest), excluded_first=200, excluded_previous=100,
        eligible=len(eligible), records=len(rows),
        inputs={str(p): sha(p) for p in (MANIFEST, FIRST, PREVIOUS, BASE / "freeze.json")},
        eligible_sha256=sha(BASE / "eligible.csv"), sample_sha256=sha(BASE / "sample.csv"),
        raw_csv_sha256=sha(BASE / "raw_records.csv"),
        raw_sha256={n: sha(DATA / f"{n}.json") for n in numbers(sample)},
    )
    save_json(BASE / "snapshot.json", snapshot)
    print(len(manifest), "complete downloads,", len(eligible), "eligible,",
          len(sample), "sampled,", len(rows), "raw posts")


def verify():
    config, manifest, eligible, sample = draw()
    snapshot = load(BASE / "snapshot.json")
    for path, fingerprint in snapshot["inputs"].items():
        require(sha(Path(path)) == fingerprint, f"Population input changed: {path}")
    require(config.items() <= snapshot.items() and len(manifest) == snapshot["manifest_records"]
            and eligible == read(BASE / "eligible.csv") and sample == read(BASE / "sample.csv"),
            "Cannot reproduce the sampling frame or draw")
    for name, field in [("eligible", "eligible"), ("sample", "sample"), ("raw_records", "raw_csv")]:
        require(sha(BASE / f"{name}.csv") == snapshot[f"{field}_sha256"], f"Changed {name}.csv")
    require(snapshot["raw_sha256"] == {n: sha(DATA / f"{n}.json") for n in numbers(sample)},
            "Sample JSON changed")
    raw = read(BASE / "raw_records.csv")
    labels = read(BASE / "manual_reference.csv")
    require(len(raw) == len(labels) == snapshot["records"], "Reference size differs from raw data")
    for row, label in zip(raw, labels):
        require(all(label[k] == row[k] for k in LABEL_FIELDS) and
                label["manual"] in {"include", "exclude"} and label["boundary_case"] in {"0", "1"}
                and label["reason"].strip() and label["manual_category"].strip(),
                f"Invalid label at raw record {row['record_no']}")
    return sample


def lock():
    require(not LOCK.exists(), "Reference already frozen")
    verify()
    files = ["manual_reference.csv", "raw_records.csv", "rubric.md", "snapshot.json",
             "sample.csv", "eligible.csv", "freeze.json"]
    save_json(LOCK, dict(reference_frozen_utc=datetime.now(UTC).isoformat(),
                        provenance="AI-assisted single adjudication of raw discussions before scoring",
                        records=len(read(BASE / "manual_reference.csv")),
                        checksums={name: sha(BASE / name) for name in files}))
    print("Reference saved and locked", sha(LOCK))


def report_metrics(output):
    rows = read(output / "reports.csv")
    truth = [int(r["manual_count"]) for r in rows]
    predicted = [int(r["review_comment_count"]) for r in rows]
    delta = [b - a for a, b in zip(truth, predicted)]
    positive = [d for a, d in zip(truth, delta) if a > 0]
    stats = dict(reports=len(rows), reference_total=sum(truth), predicted_total=sum(predicted),
                 exact=delta.count(0), within_one=sum(abs(d) <= 1 for d in delta),
                 overcounted=sum(d > 0 for d in delta), undercounted=sum(d < 0 for d in delta),
                 mean_absolute_error=mean(map(abs, delta)), median_absolute_error=median(map(abs, delta)),
                 root_mean_squared_error=math.sqrt(mean(d*d for d in delta)), mean_error=mean(delta),
                 largest_absolute_error=max(map(abs, delta)), positive_reports=len(positive),
                 exact_positive=positive.count(0), exact_zero=delta.count(0) - positive.count(0),
                 completely_correct=sum(int(r["FP"]) + int(r["FN"]) == 0 for r in rows))
    write(output / "report_metrics.csv", [stats])
    scores = read(output / "metrics.csv")[0]
    write(output / "confusion_matrix.csv", [
        dict(reference="include", counted=scores["TP"], not_counted=scores["FN"]),
        dict(reference="exclude", counted=scores["FP"], not_counted=scores["TN"])])
    write(output / "report_confusion_matrix.csv", [
        dict(reference="feedback" if actual else "zero",
             feedback=sum((a > 0) == actual and b > 0 for a, b in zip(truth, predicted)),
             zero=sum((a > 0) == actual and b == 0 for a, b in zip(truth, predicted)))
        for actual in (True, False)])
    print(stats)


def score(output):
    lock_data = load(LOCK)
    for name, fingerprint in lock_data["checksums"].items():
        require(sha(BASE / name) == fingerprint, f"Locked file changed: {name}")
    verify()
    require(not output.exists(), "Choose a new output directory to preserve the earlier results")
    # Run the exact scorer used previously, with its classifier import resolved to the frozen copy.
    sys.path.insert(0, str(FROZEN.resolve()))
    import validate_comments as scorer
    for module in (scorer, scorer.classifier):
        require(Path(module.__file__).resolve().parent == FROZEN.resolve(), "Wrong code version")
    started = datetime.now(UTC).isoformat()
    scorer.evaluate(BASE, DATA, output)
    report_metrics(output)
    save_json(output / "run.json", dict(started_utc=started, python=platform.python_version(),
              reference_lock_sha256=sha(LOCK), runner_sha256=sha(Path(__file__)),
              files={p.name: sha(p) for p in sorted(output.iterdir()) if p.is_file()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["prepare", "lock", "score"])
    parser.add_argument("--output-dir", type=Path, default=BASE / "results")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    elif args.phase == "lock":
        lock()
    else:
        score(args.output_dir)
