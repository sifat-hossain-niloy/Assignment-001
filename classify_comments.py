"""Classify published Gerrit discussions from local JSON, in manifest order.

Only rows marked 'included' contribute to review_comment_count. Each included
post is either inline or general. Replies overlap those two groups. A thread
is a distinct root with at least one included post, including standalone posts.
Owner discussion (even a short answer) is counted separately from reviewer
acknowledgements. Uncertain records are held out for manual inspection.
Disclosed AI assistance on a reviewer's post is tracked separately from
automated accounts. A standalone note about authorship is not feedback.
"""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple


# OpenDev account IDs are stable across display-name changes.
BOT_IDS = {
    22348: "Zuul",
    14384: "Quobyte CI",
    26471: "Software Factory CI",
    34420: "openstack lightbits",
    34853: "NetApp-CI",
    # https://review.opendev.org/accounts/38903/detail and Nale change 1011682
    38903: "Archon Spren (review agent)",
    38816: "Sword Nimi (coding agent)",
}
VOTES = re.compile(r"(?:[\w.-]+[+-]\d+|-[A-Za-z][\w.-]*)")
# Only strip structured notices, never an entire post that mentions copied votes.
VOTE_NOTICE = re.compile(
    r"^(?:Copied votes on follow-up patch sets have been updated|Copied Votes|Outdated Votes):"
    r"(?:\n\* [\w.-]+[+-]\d+[^\n]*)+",
    re.MULTILINE | re.IGNORECASE,
)
SUMMARY = re.compile(r"^\((\d+) comments?\)$", re.MULTILINE | re.IGNORECASE)
READY = "This change is ready for review."
LEGACY_EVENT = re.compile(
    r"(?:(?:Uploaded|Published edit on) patch set \d+(?:: Commit message was updated)?\.|"
    r"Change has been successfully merged\.?|Set Work In Progress|Set Ready For Review)"
)
# Match complete responses. An acknowledgement can also introduce a code suggestion.
ACK = re.compile(
    r"(?:thanks(?: a lot)?|thank you|lgtm|looks good(?: to me)?|done|ack(?:nowledged)?|"
    r"ok(?:ay)?|cool|yep|agreed|makes sense|sounds good|what \w+ said|"
    r"much appreciated|thanks all for (?:working on )?this|"
    r"thanks for the (?:quick |fast )?turna(?:ro|or)und)"
    r"(?:[\s,.!]+(?:thanks|thank you|lgtm|much appreciated|makes sense|looks good(?: to me)?))*"
    r"(?:\s+@\S+)?[\s,.!]*", re.IGNORECASE
)
# These describe voting logistics only. A reason about the implementation, a
# backport or a requested change must not be discarded just because it has a vote.
VOTE_COORDINATION = re.compile(
    r"(?:dropping to (?:a )?\+1 so we can merge (?:everything|the series) "
    r"(?:at once|together)(?:[.,] lgtm(?: though)?)?|"
    r"(?:ack[,.]? )?\+1 for now,? (?:i can|i'?ll) (?:flip|upgrade) to \+2 "
    r"(?:after the answer|once ci reports)(?: =\))?|"
    r"(?:code looks (?:ok|good)\. )?merging based on \d+ \+1 (?:from )?"
    r"(?:[\w-]+ )?(?:team|developers|reviewers)|single[- ]approving (?:a )?gate fix)"
    r"[.!]*", re.I
)
POSSIBLE_BOT = re.compile(
    r"\b(?:bot|ci|jenkins|automation|robot|review agent|coding agent)\b|\w+[-_]bot\b", re.I
)
AI_DISCLOSURE = re.compile(r"\bAI-assisted review\b|\breview was drafted with an AI assistant\b", re.I)
ATTRIBUTION_ONLY = re.compile(
    r"(?:correction to my previous note|correction|note): the review was drafted with "
    r"an AI assistant(?: \([^()\n]+\))?(?:, not [\w -]+)?[.!]?", re.I
)


class MessageText(NamedTuple):
    text: str
    votes: str = ""
    summary_count: int | None = None
    ready: bool = False
    vote_notice: bool = False


def clean_message(text):
    """Remove only Gerrit metadata. Keep prose accompanying votes and summaries."""
    text, header = re.subn(r"^Patch Set \d+:[ \t]*", "", text.strip().replace("\r\n", "\n"), count=1)
    first, _, rest = text.partition("\n")
    votes = ""
    if (header or first.startswith(("Code-Review", "Workflow", "Verified"))) and (
        first.strip() and all(VOTES.fullmatch(word) for word in first.split())
    ):
        votes, text = first.strip(), rest
    text, notices = VOTE_NOTICE.subn("", text.strip())
    text = text.strip()
    ready = text.split("\n")[-1] == READY
    if ready:
        text = text.removesuffix(READY).strip()
    summary = SUMMARY.search(text)
    count = int(summary[1]) if summary else None
    return MessageText(SUMMARY.sub("", text).strip(), votes, count, ready, bool(notices))


def split_command(text):
    """Separate a general CI trigger from any discussion on following lines."""
    first, _, rest = text.partition("\n")
    first = first.strip()
    if not re.fullmatch(r"recheck(?:[ :,-].*)?|check experimental", first, re.I):
        return "", text
    # Keep instructions or questions on the same line as a recheck request.
    if re.search(r"\?$|\b(?:please \w+|should|could we|can you|we need to)\b", first, re.I):
        return "", text
    return first, rest.strip()


def thread_root(comment, by_id):
    """Resolve the root even when replies occur before their parents in the JSON."""
    seen = set()
    while parent := comment.get("in_reply_to"):
        if parent in seen or parent not in by_id:
            return None
        seen.add(parent)
        comment = by_id[parent]
    return comment.get("id")


def classify(row, linked):
    """Return a category and the specific evidence for this decision."""
    tag, text = row["tag"], row["clean_text"]
    author = row["author_id"]
    if not row["record_id"]:
        return "uncertain", "Missing record ID"
    if tag.startswith("autogenerated:gerrit:"):
        return "system", f"Gerrit event {tag}"
    if row["source"] == "message":
        if LEGACY_EVENT.fullmatch(text) or text.partition("\n")[0] in {"Abandoned", "Restored"}:
            return "system", "Gerrit status event"
        if row["vote_notice"] and not text and row["summary_count"] is None:
            return "system", "Gerrit copied or outdated vote notification"
    if row["summary_count"] is not None and row["summary_count"] != len(linked):
        return "uncertain", "Announced count differs from linked comment count"
    if not text and row["summary_count"] is not None:
        return "summary", f"Only announces {len(linked)} linked comment(s)"
    if row["source"] == "message" and text:
        for comment in linked:
            if text == comment.get("message", "").strip():
                return "duplicate", f"Repeats linked comment {comment.get('id')}"
    if "SERVICE_USER" in row["author_tags"].split():
        return "bot", "Gerrit SERVICE_USER account"
    if author in BOT_IDS:
        return "bot", f"Known automation account {BOT_IDS[author]} ({author})"
    for marker in (tag, row["linked_message_tag"]):
        if marker.startswith("autogenerated:") and not marker.startswith("autogenerated:gerrit:"):
            return "bot", f"Automated post tagged {marker}"
    if not text:
        if row["ci_command"]:
            return "operational", "CI command without discussion"
        if row["ready_notice"]:
            return "system", "Ready-for-review notice"
        if row["votes"]:
            return "vote", "Vote or vote removal without discussion"
        return "empty", "No written feedback"
    if not author or not row["owner_id"]:
        return "uncertain", "Missing author or change owner ID"
    if not row["thread_root_id"]:
        return "uncertain", "Reply has a missing parent or a cyclic link"
    if POSSIBLE_BOT.search(row["author_name"] + " " + row["display_name"]) or re.match(
        r"^(Build (succeeded|failed|successful)|Starting gate jobs)", text, re.I
    ):
        return "uncertain", "Possible unmarked automation"
    if ATTRIBUTION_ONLY.fullmatch(text):
        return "metadata", "Review attribution correction without technical feedback"
    if row["ci_command"] and text.startswith(('File "', "Traceback (most recent call last)")):
        if "\n\n" in text:
            return "uncertain", "CI diagnostic followed by additional text"
        return "operational", "CI command with diagnostic output only"
    if author == row["owner_id"]:
        return "author", "Written by the change owner"
    if VOTE_COORDINATION.fullmatch(" ".join(text.split())):
        return "operational", "Voting or merge coordination only"
    if ACK.fullmatch(text):
        return "acknowledgement", "Reviewer acknowledgement without further feedback"
    if (re.fullmatch(r"yes[ .!]*", text, re.I) and row["scope"] == "general"
            and not row["in_reply_to"] and "Code-Review+" in row["votes"] + row["linked_votes"]):
        return "acknowledgement", "Standalone agreement accompanying a positive vote"
    if text.lower().strip(" .!") in {"yes", "no", "+1", "+2", "-1", "-2"} or not re.search(r"\w", text):
        return "uncertain", "Short response needs context"
    kind = "reply" if row["in_reply_to"] else "post"
    return "review", f"Non-owner {row['scope']} {kind} with independent review text"


def classify_report(raw):
    detail = raw["detail"]
    owner = detail.get("owner", {}).get("_account_id")
    # Older downloads also contain a top-level copy of detail.messages.
    messages = detail.get("messages", raw.get("messages"))
    if not isinstance(messages, list) or not isinstance(raw.get("comments"), dict):
        raise ValueError(f"Incomplete discussion for change {detail['_number']}")

    records, parents = [], {}
    for message in messages:
        body = clean_message(message.get("message", ""))
        records.append(("message", "", message, body))
        if message.get("id"):
            parents[message["id"]] = (message, body.votes)
    by_id, linked = {}, defaultdict(list)
    comment_texts = set()
    for path, comments in raw["comments"].items():
        for comment in comments:
            body = MessageText(comment.get("message", "").strip())
            records.append(("comment", path, comment, body))
            author_id = (comment.get("author") or {}).get("_account_id")
            comment_texts.add((author_id, body.text))
            if comment.get("id"):
                by_id[comment["id"]] = comment
            if comment.get("change_message_id"):
                linked[comment["change_message_id"]].append(comment)

    seen_ids, seen_text = set(), {}
    records.sort(key=lambda r: r[2].get("date") or r[2].get("updated", ""))
    for source, path, item, body in records:
        author = item.get("author") or {}
        record_id = item.get("id")
        is_message = source == "message"
        children = linked.get(record_id, []) if is_message else []
        original = item.get("message", "")
        parent_id = item.get("change_message_id")
        parent, parent_votes = parents.get(parent_id, ({}, ""))
        scope = "general" if path in ("", "/PATCHSET_LEVEL") else "inline"
        command, text = split_command(body.text) if scope == "general" else ("", body.text)
        row = {
            "change_number": detail["_number"], "project": detail["project"],
            "source": source, "record_id": record_id,
            "decision": "", "category": "", "reason": "",
            "scope": scope,
            "author_id": author.get("_account_id"), "author_name": author.get("name", ""),
            "display_name": author.get("display_name") or "",
            "owner_id": owner, "timestamp_utc": item.get("date") or item.get("updated"),
            "patch_set": item.get("patch_set", item.get("_revision_number")),
            "file_path": path, "line": item.get("line"), "side": item.get("side"),
            "in_reply_to": item.get("in_reply_to"),
            "thread_root_id": record_id if is_message else thread_root(item, by_id),
            "change_message_id": parent_id,
            "linked_message_tag": parent.get("tag") or "",
            "linked_votes": parent_votes,
            "linked_comment_count": len(children) if is_message else None,
            "summary_count": body.summary_count, "votes": body.votes, "ready_notice": body.ready,
            "vote_notice": body.vote_notice, "ci_command": command,
            "ai_assistance_disclosed": bool(
                AI_DISCLOSURE.search(original) or AI_DISCLOSURE.search(parent.get("message", ""))
            ),
            "tag": item.get("tag") or "", "author_tags": " ".join(author.get("tags", [])),
            "clean_text": text, "raw_text": original,
        }
        category, reason = classify(row, children)
        if is_message and category in {"review", "author"} and (row["author_id"], text) in comment_texts:
            category, reason = "uncertain", "Same author and text as a comment without a matching link"
        key = source, record_id
        if record_id and key in seen_ids:
            category, reason = "duplicate", "Repeated record ID in this change and source"
        seen_ids.add(key)
        # A repeated 'Done' on another line or in another thread is a different post.
        if category in {"review", "author"}:
            context = (source, row["author_id"], row["patch_set"], path, row["line"],
                       row["side"], row["in_reply_to"], text)
            if context in seen_text:
                category, reason = "uncertain", f"Possible repeated post of {seen_text[context]}"
            else:
                seen_text[context] = record_id
        row["category"], row["reason"] = category, reason
        row["decision"] = {"review": "included", "uncertain": "uncertain"}.get(category, "excluded")
        yield row


def aggregate(rows):
    categories = Counter(r["category"] for r in rows)
    reviews = [r for r in rows if r["decision"] == "included"]
    return {
        "review_comment_count": len(reviews),
        "inline_comment_count": sum(r["scope"] == "inline" for r in reviews),
        "general_comment_count": sum(r["scope"] == "general" for r in reviews),
        "reviewer_reply_count": sum(bool(r["in_reply_to"]) for r in reviews),
        "review_thread_count": len({r["thread_root_id"] for r in reviews}),
        "unique_reviewer_count": len({r["author_id"] for r in reviews}),
        "author_comment_count": categories["author"],
        "author_reply_count": sum(r["category"] == "author" and bool(r["in_reply_to"]) for r in rows),
        "acknowledgement_count": categories["acknowledgement"],
        "bot_comment_count": categories["bot"],
        "system_event_count": categories["system"],
        "vote_only_count": categories["vote"],
        "summary_count": categories["summary"],
        "operational_count": categories["operational"],
        "metadata_count": categories["metadata"],
        "duplicate_count": categories["duplicate"],
        "empty_count": categories["empty"],
        "uncertain_count": categories["uncertain"],
        "raw_message_count": sum(r["source"] == "message" for r in rows),
        "raw_comment_count": sum(r["source"] == "comment" for r in rows),
    }


AUDIT_COLUMNS = (
    "change_number project decision category reason source scope record_id author_id "
    "author_name display_name owner_id timestamp_utc patch_set file_path line side in_reply_to thread_root_id "
    "change_message_id linked_message_tag linked_comment_count summary_count votes ready_notice tag author_tags "
    "linked_votes vote_notice ci_command ai_assistance_disclosed clean_text raw_text"
).split()


def export(manifest, output_dir, limit=None):
    with manifest.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        reports = list(islice(reader, limit))
    if not reports:
        raise ValueError("No reports selected")
    numbers = [int(report["change_number"]) for report in reports]
    if len(numbers) != len(set(numbers)):
        raise ValueError("Duplicate change numbers in manifest")

    # Ignore .part downloads. Never turn missing reports into zero-review reports.
    output_dir.mkdir(parents=True, exist_ok=True)
    totals = Counter()
    with TemporaryDirectory(dir=output_dir) as temp:
        audit_path = Path(temp) / "classified_comments.csv"
        counts_path = Path(temp) / "report_counts.csv"
        with (audit_path.open("w", encoding="utf-8", newline="") as audit_file,
              counts_path.open("w", encoding="utf-8", newline="") as counts_file):
            audit = csv.DictWriter(audit_file, fieldnames=AUDIT_COLUMNS)
            counts = csv.DictWriter(counts_file, fieldnames=[*reports[0], *aggregate([])])
            audit.writeheader()
            counts.writeheader()
            for number, report in zip(numbers, reports):
                path = manifest.parent / f"{number}.json"
                raw = json.loads(path.read_text(encoding="utf-8"))
                if raw["detail"]["_number"] != number:
                    raise ValueError(f"Change number mismatch in {path}")
                rows = list(classify_report(raw))
                stats = aggregate(rows)
                audit.writerows(rows)
                counts.writerow({**report, **stats})
                totals.update(stats)
                totals["zero_reviews"] += stats["review_comment_count"] == 0
        for path in (audit_path, counts_path):
            path.replace(output_dir / path.name)
    print(f"{len(reports)} reports, {totals['zero_reviews']} with zero included reviews")
    print(f"{totals['review_comment_count']} included, {totals['uncertain_count']} uncertain")
    print(f"Saved classified_comments.csv and report_counts.csv in {output_dir}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("data/closed_changes_2026_11.csv"))
    parser.add_argument("--limit", type=int, help="Use only the first N rows of the input CSV")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    sample = f"first_{args.limit}" if args.limit else "all"
    output_dir = args.output_dir or args.csv.parent / "analysis" / sample
    try:
        export(args.csv, output_dir, args.limit)
    except (KeyError, OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Classification stopped: {error}\n")


if __name__ == "__main__":
    main()
