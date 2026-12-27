"""Classify published Gerrit discussions from local JSON, in manifest order.

Only rows marked 'included' contribute to review_comment_count. Each included
post is either inline or general. Replies overlap those two groups. A thread
is a distinct root with at least one included post, including standalone posts.
Owner discussion (even a short answer) is counted separately from reviewer
acknowledgements and non-owner implementation updates. Uncertain records are
held out for manual inspection.
Disclosed AI assistance on a reviewer's post is tracked separately from
automated accounts. A standalone note about authorship is not feedback.
"""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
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
    r"(?:thanks(?: a lot)?|thank you|lgtm|ltgm|looks good(?: to me)?|done|ack(?:nowledged)?|"
    r"ok(?:ay)?|cool|yep|agreed|makes sense|sounds good|what \w+ said|"
    r"much appreciated|thanks all for (?:working on )?this|"
    r"thanks for the (?:quick |fast )?turna(?:ro|or)und)"
    r"(?:[\s,.!]+(?:thanks|thank you|lgtm|much appreciated|makes sense|looks good(?: to me)?))*"
    r"(?:\s+@\S+)?[\s,.!]*", re.IGNORECASE
)
# Entire short replies only. A name after thanks is optional, but further
# discussion, especially suggestions or questions, must survive.
ACK_PHRASE = re.compile(
    r"(?:lgtm|ltgm|perfect|ok(?:ay)?|(?:the )?(?:code|plan|patch|change) lgtm|"
    r"(?:no,? )?(?:this|that|it)(?:'s| is) (?:fine|good|great)|"
    r"looks (?:good|straight[- ]?forward)(?: to me)?|"
    r"(?:thanks|thank you)(?: (?:@\S+|(?-i:[A-Z][\w'-]*)))?"
    r"(?: for (?:testing|checking|reviewing|fixing|working on|addressing) "
    r"(?:(?:it|this|that)(?: patch| change)?|(?:my |the )?comments))?)",
    re.I,
)
VENDOR_TRIGGER = re.compile(r"(?:run|rerun|recheck|trigger)[-_][\w.-]+(?:\s+ci)?", re.I)
BUILD_HEADING = re.compile(r"(?:[\w./()+-]+ ){1,10}(?:ci|jenkins|pipeline|continuous integration)[:.]?", re.I)
BUILD_STATUS = re.compile(r"build (?:succeeded|failed|successful|aborted)(?: \([^)]+\))?[.:]?", re.I)
SINGLE_JOB = re.compile(r"build (?:succeeded|failed|successful|aborted): [\w./+-]+: "
                        r"logs?: https?://\S+ : (?:SUCCESS|FAILURE|ABORTED)", re.I)
JOB_RESULT = re.compile(
    r"[-*] [\w./+-]+ (?:https?://\S+|build/[\w-]+) : "
    r"(?:SUCCESS|FAILURE|RETRY_LIMIT|TIMED_OUT|ABORTED|SKIPPED|POST_FAILURE)"
    r"(?: in [\d.hms :]+(?:min)?)?(?: \(non-voting\))?", re.I,
)
LOG_LINK = re.compile(r"(?:(?:[\w./+-]+ ){0,4}logs?(?: \([\w ]+\))?: )?https?://\S+", re.I)


def build_decision(text, ci_identity):
    """Require a complete report template. A human can paste logs to explain a bug."""
    if SINGLE_JOB.fullmatch(text):
        return "bot", "Structured CI build status with job name, log URL and result"
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    if lines and BUILD_HEADING.fullmatch(lines[0]):
        lines.pop(0)
    if not lines or not BUILD_STATUS.fullmatch(lines[0]):
        return None
    body = lines[1:]
    if not all(JOB_RESULT.fullmatch(s) or LOG_LINK.fullmatch(s) for s in body):
        return None  # Additional prose may be a diagnosis.
    if body and (ci_identity or any(JOB_RESULT.fullmatch(s) for s in body)):
        return "bot", "Structured CI build result with job or log details"
    return "uncertain", "Build status without an identifiable job result"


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
APPROVAL = re.compile(
    r"(?:(?:single|fast|self)[- ](?:approving|tracking) (?:an? )?(?:[\w-]+ ){0,2}(?:fix|issue|patch|change)|"
    r"(?:auto[- ]?)?generated (?:patch|change)[,. ]+(?:lgtm|looks (?:ok|good))"
    r"(?:[,. ]+fast[- ](?:approving|tracking))?|"
    r"(?:code )?lgtm[., ]+(?:reviewed by [\w /-]{1,50},? (?:merging|approving)|"
    r"(?:i(?:'ll| will) |will )?(?:do |give )?\+[12] (?:after|once|when) "
    r"(?:[\w'-]+ ){0,3}comments? (?:is|are) (?:addressed|resolved)|"
    r"waiting (?:on|for) [\w-]+ to pass(?: to (?:bump|upgrade) to \+[12])?))"
    r"[.!]*", re.I,
)
REVIEW_REQUEST = re.compile(
    r"(?:(?:hi|hello|hey) [@\w.-]+[,!]? |@?[\w.-]+,? )?"
    r"(?:(?:can|could|would) you )?(?:please )?(?:review|take a look at) "
    r"(?:this|the)(?: (?:patch|change|pr))?(?: please| asap| as soon as possible)?[.?!]*", re.I,
)
THREAD_STATUS = re.compile(
    r"(?:(?:marking|flagging) (?:[\w ]{1,32} as )?(?:unresolved|resolved|done)"
    r"(?: *[-:] *(?:suggested )?(?:edit|comment|suggestion) (?:above|below))?|"
    r"resolving (?:due to|because of) (?:formatting|duplication)|"
    r"(?:please )?resolve (?:the |these )?merge conflicts?)[.!]*", re.I,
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
    if VENDOR_TRIGGER.fullmatch(first):
        return first, rest.strip()
    if not re.fullmatch(r"recheck(?:[ :,-].*)?|check experimental", first, re.I):
        return "", text
    # Keep instructions or questions on the same line as a recheck request.
    if re.search(r"\?$|\b(?:please \w+|should|could we|can you|we need to)\b", first, re.I):
        return "", text
    return first, rest.strip()


def coordination(text, general):
    """Recognize complete logistics posts without relying on a particular project."""
    if VOTE_COORDINATION.fullmatch(text) or THREAD_STATUS.fullmatch(text):
        return "operational", "Voting, merge or thread coordination only"
    if re.fullmatch(r"(?:want|need|waiting for) @?[\w.'-]+(?:'s)? "
                    r"(?:opinion|input|review) (?:on|about) [\w -]{1,50}[.!]*", text, re.I):
        return "uncertain", "Request for input on a topic without a clear finding"
    if re.fullmatch(r"(?:marking|leaving|keeping) (?:[\w ]{1,28} )(?:as )?(?:open|unresolved)"
                    r" (?:so|until) [^?!.]{1,65}[.!]?", text, re.I):
        return "uncertain", "Thread status with context to verify"
    if not general:
        return None
    if APPROVAL.fullmatch(text) or REVIEW_REQUEST.fullmatch(text):
        return "operational", "Review invitation or approval logistics only"
    # A request for another person's input may itself raise a specific issue.
    # Avoid deciding from a mention or an LGTM prefix alone.
    if len(text) < 200 and not re.search(r"\b(?:should|must|fix|add|remove|instead|fails?)\b", text, re.I):
        if ((text.count("?") == 1 and REVIEW_REQUEST.fullmatch(text.partition("?")[0])
             and re.match(r" *(?:because|thanks|thank you)\b", text.partition("?")[2], re.I)) or
                re.fullmatch(r"(?:want|need|waiting for) @[\w.@/-]+(?: / @[\w.@-]+)* "
                             r"(?:agreement|approval|review)[.!]*", text, re.I)):
            return "uncertain", "Review request with possible additional context"
        if re.search(r"\b(?:waiting (?:on|for) .{0,40}\bci\b|(?:upgrading|changing|adding) "
                     r"(?:a |(?:my )?vote (?:to )?)?[+-][12]\b)", text, re.I):
            return "uncertain", "Possible vote or CI status update"
    return None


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
            if (author and (comment.get("author") or {}).get("_account_id") == author
                    and row["patch_set"] == comment.get("patch_set")
                    and text == comment.get("message", "").strip()):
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
    ci_identity = bool(POSSIBLE_BOT.search(row["author_name"] + " " + row["display_name"]))
    if row["scope"] == "general":
        build = build_decision(text, ci_identity)
        if build:
            return build
    if ci_identity or re.match(r"^Starting gate jobs", text, re.I):
        return "uncertain", "Possible unmarked automation"
    if ATTRIBUTION_ONLY.fullmatch(text):
        return "metadata", "Review attribution correction without technical feedback"
    if row["ci_command"] and text.startswith(('File "', "Traceback (most recent call last)")):
        if "\n\n" in text:
            return "uncertain", "CI diagnostic followed by additional text"
        return "operational", "CI command with diagnostic output only"
    if author == row["owner_id"]:
        return "author", "Written by the change owner"
    if re.match(r"^(?:(?:forwarded )?(?:reply|response|message) from|on behalf of) [^:\n]{1,64}:", text, re.I):
        return "uncertain", "Forwarded response with unclear original authorship"
    compact = " ".join(text.split())
    logistics = coordination(compact, row["scope"] == "general")
    if logistics:
        return logistics
    phrases = re.split(r"[,!.;]+ +", compact.rstrip(",!.;"))
    if (ACK.fullmatch(text) or ACK_PHRASE.fullmatch(compact.rstrip(".!")) or
            all(ACK_PHRASE.fullmatch(s) for s in phrases)):
        return "acknowledgement", "Reviewer acknowledgement without further feedback"
    if (re.fullmatch(r"yes[ .!]*", text, re.I) and row["scope"] == "general"
            and not row["in_reply_to"] and "Code-Review+" in row["votes"] + row["linked_votes"]):
        return "acknowledgement", "Standalone agreement accompanying a positive vote"
    if text.lower().strip(" .!") in {"yes", "no", "+1", "+2", "-1", "-2"} or not re.search(r"\w", text):
        return "uncertain", "Short response needs context"
    kind = "reply" if row["in_reply_to"] else "post"
    return "review", f"Non-owner {row['scope']} {kind} with independent review text"


# Use the upload that was current at posting time. A reply can still point at
# an older patch set, and a subsequent uploader can resume reviewing later.
UPLOAD_TAGS = {"autogenerated:gerrit:newPatchSet", "autogenerated:gerrit:newWipPatchSet"}
REPLY_TAG = re.compile(r"(?:^|[-_.:])review[-_.:](?:replies|responses?)$", re.I)
CHANGE_VERBS = (r"(?:added|addressed|applied|bumped|changed|corrected|created|dropped|fixed|"
                r"implemented|moved|removed|reordered|replaced|reworked|rewrapped|updated)")
OWN_EDIT = re.compile(r"\b(?:I|we)(?:'ve| have| just| already| also)? " + CHANGE_VERBS +
                      r"\b|\b(?:what changed in patch set|addressed (?:all )?(?:your |review )?comments|"
                      r"implemented your suggestion)\b", re.I)
EDIT_REPLY = re.compile(r"^(?:patch set \d+:\s*)?(?:done|replied|marking addressed|" + CHANGE_VERBS + r")\b", re.I)
REVIEW_CUE = re.compile(
    r"^(?:add|remove|avoid|replace|rename|consider|use|suggest)\b|"
    r"\b(?:(?:can|would|could) you|you (?:should|need to)|i (?:suggest|recommend)|"
    r"please (?!see\b)|what if|why (?:do|is|are|not)|should we|have you|how about|"
    r"(?:this|that|it) still (?:fails?|breaks?|leaks?|crashes?)|"
    r"(?:we|you) (?:must|should)|(?:can|could) we)\b", re.I,
)


def contributor_response(row, current, parent, reply):
    """Require conversational evidence as well as a non-owner upload."""
    if (not current or current["author_id"] != row["author_id"]
            or not current["timestamp_utc"] or not row["timestamp_utc"]):
        return None
    revision = current["patch_set"]
    if not revision or not row["patch_set"] or row["patch_set"] > revision:
        return None
    # Quoted replies may describe edits made by someone else.
    text = re.sub(r"(?m)^[ \t]*>.*$", "", row["clean_text"]).strip()
    same_batch = (parent.get("author") or {}).get("_account_id") == row["author_id"]
    tagged = REPLY_TAG.search(row["tag"]) or (same_batch and REPLY_TAG.search(row["linked_message_tag"]))
    reply_author = (reply.get("author") or {}).get("_account_id")
    external_reply = reply_author and reply_author not in (row["author_id"], row["owner_id"])
    context = f"Uploader of PS{revision}"
    edit = OWN_EDIT.search(text) or (EDIT_REPLY.match(text) and (external_reply or tagged))
    if REVIEW_CUE.search(text):
        if edit or re.search(r"\b(?:can i please|i will (?:fix|try))\b", text, re.I):
            return "uncertain", context + " mixing implementation and review cues"
        return None
    if (edit or tagged or external_reply) and row["timestamp_utc"] == current["timestamp_utc"]:
        return "uncertain", context + " and edit response share a timestamp"
    if edit:
        if "?" in text or re.search(r"\b(?:my (?:mind|setup|checkout)|(?:found|noticed) (?:a|that))\b",
                                    text, re.I):
            return "uncertain", context + " may also be reporting a finding or question"
        return "implementer", context + " describing their own edits"
    if tagged:
        return "uncertain", context + " in a review-reply batch without an explicit edit"
    if external_reply and (current["streak"] > 1 or re.search(
            r"\b(?:you are right|you asked|as requested)\b", text, re.I)):
        return "uncertain", context + " may be answering feedback on their implementation"
    if (current["streak"] > 1 and row["scope"] == "general" and len(text.split()) <= 15
            and re.fullmatch(r"[\w /-]*\btested\b[\w ,/-]*\b(?:working|works|passed|ok)[.!]*", text, re.I)):
        return "uncertain", context + " reporting a test status after consecutive uploads"
    return None


def linked_summary(row, batch):
    """Evaluate a general note only against findings in the same review submission."""
    if row["scope"] != "general" or not batch or not row["patch_set"]:
        return None
    if not any(item.get("id") and item["id"] != row["record_id"]
               and (item.get("author") or {}).get("_account_id") == row["author_id"]
               and item.get("patch_set") == row["patch_set"]
               and item.get("message", "").strip() and not ACK.fullmatch(item["message"].strip())
               for item in batch):
        return None
    text = " ".join(row["clean_text"].split())
    if (len(text) > 180 or REVIEW_CUE.search(text) or "?" in text
            or re.search(r"\b(?:add|remove|avoid|replace|rename|must|instead|fails?|breaks?)\b", text, re.I)):
        return None
    if re.fullmatch(r"(?:just |left |added )?(?:a|one|some|a few|\d+) "
                    r"(?:inline )?(?:comments?|suggestions?|questions?|nits?)"
                    r"(?: (?:below|inline|above))?[.!]*", text, re.I):
        return "summary", "Only announces comments in the same Gerrit submission"
    if re.search(r"\b(?:see .{0,16}inline|noted inline)\b|"
                 r"^(?:just )?(?:one|a|few|two|three|\d+) (?:more )?"
                 r"(?:nit|comment|question|suggested edit)s?\b", text, re.I):
        return "uncertain", "Possible recap of linked feedback in the same submission"
    return None


def repost_key(row):
    """Narrow formatting check for long, rapid, top-level reposts only."""
    if (row["scope"] != "general" or row["in_reply_to"] or not row["patch_set"]
            or not row["timestamp_utc"] or len(row["clean_text"].split()) < 40):
        return None
    text = row["clean_text"]
    numbers = re.findall(r"(?m)^[ \t]*(\d{1,3})[.)][ \t]+", text)
    if len(numbers) >= 2 and numbers == [str(i + 1) for i in range(len(numbers))]:
        text = re.sub(r"(?m)^[ \t]*\d{1,3}[.)][ \t]+", "", text)
    text = re.sub(r"(\x60+)([^\x60\n]+)\1", r"\2", text)
    # Allow an omitted introductory pronoun. Preserve case, operators, values
    # and negations. Never treat a general string similarity score as evidence.
    text = " ".join(text.split()).removeprefix("I ")
    return row["source"], row["author_id"], row["patch_set"], text


def prior_repost(row, recent):
    signature = repost_key(row)
    if signature is None:
        return None
    try:
        when = datetime.fromisoformat(row["timestamp_utc"])
    except ValueError:
        return None
    if signature in recent:
        then, record = recent[signature]
        if timedelta() <= when - then <= timedelta(minutes=5):
            return record
    recent[signature] = when, row["record_id"]
    return None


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
            comment_texts.add((author_id, comment.get("patch_set"), body.text))
            if comment.get("id"):
                by_id[comment["id"]] = comment
            if comment.get("change_message_id"):
                linked[comment["change_message_id"]].append(comment)

    # Bare run-foo can also be a literal identifier. A matching explicit CI
    # invocation in this discussion provides evidence of the shorthand.
    triggers = set()
    for _, path, _, body in records:
        first = body.text.partition("\n")[0].strip().casefold()
        if path in ("", "/PATCHSET_LEVEL") and first.endswith(" ci") and VENDOR_TRIGGER.fullmatch(first):
            triggers.add(first.split()[0])

    seen_ids, seen_text, recent = set(), {}, {}
    current = None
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
        if (category == "operational" and not text and VENDOR_TRIGGER.fullmatch(command)
                and " " not in command and command.casefold() not in triggers):
            category, reason = "uncertain", "Possible CI trigger without a matching explicit CI request"
        if is_message and (row["tag"] in UPLOAD_TAGS or (
                not row["tag"] and category == "system" and
                re.match(r"^(Uploaded|Published edit on) patch set ", text))):
            streak = current["streak"] if current and current["author_id"] == row["author_id"] else 0
            current = dict(author_id=row["author_id"], patch_set=row["patch_set"],
                           timestamp_utc=row["timestamp_utc"], streak=streak + 1)
        row["latest_uploader_id"] = current["author_id"] if current else None
        row["latest_patch_set"] = current["patch_set"] if current else None
        if category == "review":
            response = contributor_response(row, current, parent, by_id.get(row["in_reply_to"], {}))
            if response:
                category, reason = response
        if category == "review":
            batch = children if is_message else linked.get(parent_id, [])
            recap = linked_summary(row, batch)
            if recap:
                category, reason = recap
        if (is_message and category in {"review", "author"} and
                (row["author_id"], row["patch_set"], text) in comment_texts):
            category, reason = "uncertain", "Same author and text as a comment without a matching link"
        key = source, record_id
        if record_id and key in seen_ids:
            category, reason = "duplicate", "Repeated record ID in this change and source"
        seen_ids.add(key)
        # A repeated 'Done' on another line or in another thread is a different post.
        if category in {"review", "author"}:
            region = tuple(sorted((item.get("range") or {}).items()))
            context = (source, row["author_id"], row["patch_set"], path, row["line"],
                       row["side"], region, row["in_reply_to"], text)
            if context in seen_text:
                category, reason = "uncertain", f"Possible repeated post of {seen_text[context]}"
            else:
                seen_text[context] = record_id
        if category == "review" and (prior := prior_repost(row, recent)):
            category, reason = "uncertain", f"Possible rapid reformatted repost of {prior}"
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
        "implementer_count": categories["implementer"],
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
    "linked_votes vote_notice ci_command ai_assistance_disclosed latest_uploader_id latest_patch_set clean_text raw_text"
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
