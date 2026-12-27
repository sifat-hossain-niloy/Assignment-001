# Codex CLI session for implementation and analysis

This partial export covers one session. It includes 24 prompts, 24 final replies, 90 progress updates and 527 tool actions.

Entries appear in session order. Chat timestamps and the download start time are omitted. Dates in OpenDev records and code examples are preserved. Commands include exit codes, and edits list affected files. Raw tool output and internal metadata are excluded. Local paths are abbreviated.

## 1. Prompt

````text
i need to collect code review comments from opendev for all the reports closed in november 2026
thinking of using python with gerrit rest api for this
can you check how their api works and try fetching a sample report along with its comments. also check how we can filter by closing date and handle pagination and bot comments. dont write any scripts yet lets figure out the approach first
````

## 2. Assistant update

````text
I’ll check OpenDev’s Gerrit documentation and try a few read-only API requests. I’ll use a real change to see how closing dates, pagination, and bot comments show up, and leave the workspace untouched.
````

## 3. Command · completed · exit 0

````text
pwd; ls -la; command -v jq; command -v curl
````

## 4. Web lookup

````text
site:docs.opendev.org opendev gerrit code review review.opendev.org version gerrit API
````

## 5. Web lookup

````text
site:docs.opendev.org opendev gerrit code review review.opendev.org version gerrit API
````

## 6. Command · completed · exit 0

````text
curl -sS -i --max-time 20 -H 'Accept: application/json' 'https://review.opendev.org/config/server/version'
curl -sS -i --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:closed after:2026-11-01 before:2026-12-01' -d 'n=2'
````

## 7. Web lookup

````text
'mergedafter'
````

## 8. Command · completed · exit 0

````text
curl -fsS --max-time 20 -H 'Accept: application/json' 'https://review.opendev.org/changes/996822/comments' | tail -n +2 | jq 'to_entries[]|.key, (.value|length),(.value[]|{id,patch_set,line,author:.author.name, in_reply_to,tag,updated,message:.message[:240]})'
curl -fsS --max-time 20 -H 'Accept: application/json' 'https://review.opendev.org/changes/996822/messages' | tail -n +2 | jq 'length, (.[0]), (.[]|[._revision_number,.date[:10],.author.name,.author._account_id,.author.tags,.tag,.message[:95]])' -c
````

## 9. Command · completed · exit 0

````text
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:merged mergedafter:2026-11-01 mergedbefore:2026-12-01' -d 'n=2&S=0' | tail -n +2 | jq -c '.[]|[._number,.project,.submitted,.updated,._more_changes]'
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:merged mergedafter:2026-11-01 mergedbefore:2026-12-01' -d 'n=2&S=2' | tail -n +2 | jq -c '.[]|[._number,.project,.submitted,.updated,._more_changes]'
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:abandoned abandonedafter:2026-11-01' -d 'n=1' | head -c 350
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:abandoned after:2026-11-01 before:2026-12-01' -d 'n=3&o=MESSAGES&o=DETAILED_ACCOUNTS' | tail -n +2 | jq -c '.[]|[._number,.project,.submitted,.updated,.total_comment_count,._more_changes,(.messages[]|select(.tag|tostring|test("abandon|restor";"i"))|[.date,.tag,.message[:150]])]'
````

## 10. Web lookup

````text
'_more_changes'
````

## 11. Command · completed · exit 0

````text
curl -sS --max-time 20 -H 'Accept: application/json' -w '\n%{http_code}\n' 'https://review.opendev.org/changes/996822/robotcomments' | head -c 400
curl -sS --max-time 20 -H 'Accept: application/json' 'https://review.opendev.org/changes/996822/comments' | tail -n +2 | jq -c '.["nova/compute/claims.py"][2:4] | .[] | del(.author.email)'
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:abandoned after:2026-11-01' -d 'n=2&o=MESSAGES&o=DETAILED_ACCOUNTS' | tail -n +2 | jq -c '.[]|[._number,.project,.created,.updated,.total_comment_count,._more_changes,(.messages[]|select(.tag|tostring|test("abandon|restor";"i"))|[.date,.tag,.message[:150]])]'
curl -sS --max-time 20 -H 'Accept: application/json' 'https://review.opendev.org/changes/996822?o=MESSAGES&o=DETAILED_ACCOUNTS' | tail -n +2 | jq -c '{project,subject,status,submitted,updated,total_comment_count,messages:(.messages|length),service_users:([.messages[]|select(.author.tags // [] |index("SERVICE_USER"))]|length),by_tag:(.messages|group_by(.tag)|map({tag:.[0].tag,count:length,authors:(map(.author.name)|unique)}))}'
````

## 12. Assistant update

````text
The live API returned a Nova change with 15 published comments and 53 timeline messages. I also found a November merge updated in December, so a search limited to November updates would miss it. I’ll check how to catch abandonments, including changes that were later restored.
````

## 13. Command · completed · exit 0

````text
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=after:2026-11-01 comment:"Restored" -status:abandoned' -d 'n=6&o=MESSAGES' | tail -n +2 | jq -c '.[]|[._number,.project,.status,.created,.updated,._more_changes,(.messages[]|select(.tag|tostring|test("abandon|restor";"i"))|[.date,.tag])]'
curl -sS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=after:2026-11-01 before:2026-12-01 comment:"Abandoned" -status:abandoned' -d 'n=6&o=MESSAGES' | tail -n +2 | jq -c '.[]|[._number,.project,.status,.created,.updated,._more_changes,(.messages[]|select(.tag|tostring|test("abandon|restor";"i"))|[.date,.tag])]'
````

## 14. Web lookup

````text
'SERVICE_USER' in https://review.opendev.org/Documentation/rest-api-accounts.html
````

## 15. Command · completed · exit 0

````text
curl -fsS --max-time 20 'https://review.opendev.org/Documentation/rest-api-changes.html' | grep -E 'id="(list-change-comments|list-change-messages|list-changes|change-info|comment-info|review-input|query-changes)"' | head -15
curl -fsS --max-time 20 'https://review.opendev.org/Documentation/user-search.html' | grep -E 'id="(before|after|mergedafter|mergedbefore|status|search-operators)"' | head -10
curl -fsS --max-time 20 -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=after:2026-11-01 change:1016670' -d 'n=1&o=MESSAGES&o=DETAILED_ACCOUNTS' | tail -n +2 | jq -c '.[]|[._number,.project,.status,.subject,.updated,(.messages[]|select(.tag|tostring|test("abandon|restor";"i"))|[.date,.tag])]'; git status --short
````

## 16. Assistant reply

````text
Python with Gerrit’s REST API is a good fit for this. I checked OpenDev’s documentation and successfully fetched real November 2026 code reviews, including their comments, without authentication.

**No scripts have been written, and your workspace is unchanged.**

## 1. How the API works

OpenDev is currently running Gerrit `3.14.6-dirty`.

**Base URL:** `https://review.opendev.org`

| Endpoint | Purpose |
|---|---|
| [`/changes/`](https://review.opendev.org/changes/?q=status:closed&n=5) | Search and filter code reviews |
| [`/changes/996822/detail`](https://review.opendev.org/changes/996822/detail) | Retrieve change details |
| [`/changes/996822/messages`](https://review.opendev.org/changes/996822/messages) | Retrieve review discussions, votes and system messages |
| [`/changes/996822/comments`](https://review.opendev.org/changes/996822/comments) | Retrieve published comments across all patch sets |

One important detail for Python is that Gerrit prepends `)]}'` to its JSON responses. We'll need to remove that first line before parsing the JSON.

[Official REST API documentation](https://review.opendev.org/Documentation/rest-api.html)

## 2. Sample report I fetched

[Change #996822 — Fix PCI cleanup when a move claim is aborted](https://review.opendev.org/c/openstack/nova/+/996822)

| Field | Value |
|---|---|
| Project | openstack/nova |
| Branch | master |
| Author | Mike Lowe |
| Status | MERGED |
| Created | 10 July 2026 |
| Closed | 30 November 2026, 23:22:13 UTC |
| Patch sets | 3 |
| Published comments | 15 |
| Timeline messages | 53 |
| Unresolved comments | 0 |

### Sample review conversation

**File:** `nova/compute/claims.py`  
**Line:** 85  
**Patch set:** 2

**Ghanshyam Maan — 16 November 2026**

> this might have left when we fixed this abort(), can you fix this logging also to use self.instance_ref

**Mike Lowe — 17 November 2026**

> Done

The API also provides the comment ID, parent comment ID, author account ID, timestamp and resolution status. We can use these to reconstruct conversations.

[View raw comments](https://review.opendev.org/changes/996822/comments) · [View raw messages](https://review.opendev.org/changes/996822/messages)

The 15 published comments were distributed as follows.

| Location | Comments |
|---|---:|
| `/PATCHSET_LEVEL` | 4 |
| `nova/compute/claims.py` | 10 |
| `nova/pci/manager.py` | 1 |

We should collect **both messages and comments** because some review discussions appear only in one of them.

## 3. Filtering by closing date

This is the most important part to get right.

Gerrit considers two statuses closed.

- `MERGED` — accepted and merged.
- `ABANDONED` — discontinued without merging.

### Merged reports

Gerrit supports dedicated merge-date filters. I tested this query successfully.

```text
status:merged mergedafter:2026-11-01 mergedbefore:2026-12-01
```

[Try the API query](https://review.opendev.org/changes/?q=status:merged+mergedafter:2026-11-01+mergedbefore:2026-12-01&n=5)

We'll verify the returned `submitted` timestamp against the exact November UTC interval because Gerrit's date boundaries are inclusive.

### Abandoned reports

I tested `abandonedafter`, and OpenDev returned an unsupported operator error.

We'll need to retrieve candidates using:

```text
status:abandoned after:2026-11-01
```

Then examine their messages for the event tag `autogenerated:gerrit:abandon` and filter its timestamp in Python.

I verified this with [change #1018097](https://review.opendev.org/c/openstack/ironic/+/1018097), which was abandoned on 30 November 2026 at 20:08:37 UTC.

### Why we shouldn't simply use `status:closed`

The following seemingly straightforward query can produce incorrect results.

```text
status:closed after:2026-11-01 before:2026-12-01
```

Gerrit's `after` and `before` operators filter by **last modification date**.

I found an actual example that demonstrates the problem.

| Change | Merged | Last updated |
|---|---|---|
| [#1008149](https://review.opendev.org/c/openstack/ironic/+/1008149) | 30 Nov 2026 | 23 Dec 2026 |

That query would miss this November merge.

There's another edge case. [Change #1016670](https://review.opendev.org/c/openstack/neutron/+/1016670) was abandoned on November 23 and restored on November 24. If we want every closure event, including subsequently reopened reports, we'll need a broader candidate search across all statuses and inspect event histories.

[Official Gerrit search operators](https://review.opendev.org/Documentation/user-search.html#search-operators)

## 4. Handling pagination

Gerrit uses offset-based pagination.

| Parameter | Meaning |
|---|---|
| `n` | Requested number of results |
| `S` | Number of results to skip |
| `_more_changes` | Indicates whether more results exist |

I tested pagination using two results per page.

| Request | Returned change IDs | More available |
|---|---|---|
| `n=2&S=0` | 1008149, 1012101 | Yes |
| `n=2&S=2` | 1016212, 1016063 | Yes |

For the actual collection, I'd start with 100 results per page.

1. Request the first page with `S=0`.
2. Process and save the results.
3. Check `_more_changes` on the last record.
4. Increase `S` by the number of records actually returned.
5. Repeat until no more results remain.

We'll also deduplicate using the change number and save progress so interrupted downloads can resume.

[Pagination documentation](https://review.opendev.org/Documentation/rest-api-changes.html#list-changes)

## 5. Handling bot comments

OpenDev has substantial automated activity. In our sample, **30 of the 53 timeline messages came from accounts explicitly marked as service users**, with additional automated messages from unmarked accounts.

These are some actual examples I found.

| Author | Tag | Classification |
|---|---|---|
| Zuul | `autogenerated:zuul:check` | Bot |
| Zuul | `autogenerated:zuul:gate` | Bot |
| Quobyte CI | Missing | Bot, marked `SERVICE_USER` |
| openstack lightbits | `autogenerated:jenkins-gerrit-trigger` | Bot |
| Mike Lowe | `autogenerated:gerrit:newPatchSet` | System event |
| Ghanshyam Maan | Missing | Human reviewer |

I also tested `/robotcomments`. OpenDev returned HTTP 404 with `robot comments unsupported`.

### Recommended filtering strategy

Use multiple signals together.

- **Account tags** — Check whether `author.tags` contains `SERVICE_USER`.
- **Message tags** — Identify `autogenerated:` messages and distinguish CI activity from Gerrit events.
- **Known account IDs** — Maintain a verified list of bot accounts, such as Zuul (`22348`).
- **Message content** — Flag build logs, automated results and command-only messages such as `recheck` separately.
- **Review notifications** — Exclude empty vote-only messages and summaries such as `(4 comments)` from the discussion text.

We should preserve the raw data and add classification fields. That way we can adjust filtering later without downloading everything again.

[Account documentation](https://review.opendev.org/Documentation/rest-api-accounts.html) · [Review tag documentation](https://review.opendev.org/Documentation/rest-api-changes.html#review-input)

## 6. Recommended collection approach

I'd structure the eventual Python workflow like this.

```text
Search Gerrit changes
         │
         ▼
Paginate through candidates
         │
         ▼
Verify actual closing timestamps
         │
         ▼
Collect messages and published comments
         │
         ▼
Identify bots and system events
         │
         ▼
Reconstruct comment threads
         │
         ▼
Save raw and cleaned datasets
```

We can also use `o=MESSAGES&o=DETAILED_ACCOUNTS` in the search request, which I verified works. This can reduce the number of individual API requests.

For storage, I'd recommend three datasets.

| Dataset | Contents |
|---|---|
| `changes.csv` | Change metadata, project, subject, status, creation and closing dates |
| `comments.csv` | Cleaned human discussions, file paths, line numbers, authors, timestamps and reply relationships |
| `raw.jsonl` | Original API responses for reproducibility |

## 7. Scope I'd recommend

Before implementing, my proposed defaults are:

- **Projects** — All publicly accessible OpenDev repositories.
- **Closing period** — November 1–30, 2026, UTC.
- **Statuses** — Merged and abandoned.
- **Comments** — Complete discussion history across all patch sets, including comments written before November.
- **Authors** — Human reviewers and change authors, with their roles recorded.
- **Bots** — Retained in raw data and excluded from the cleaned dataset.
- **Reopened changes** — Record November closure events and flag subsequent restorations separately.

The distinction between currently closed reports and reports that experienced a closure during November is worth settling before implementation. It will affect both the dataset and the number of API requests required.
````

## 17. Prompt

````text
Alright let's go with Python and requests
For now let's consider reports that are currently merged or abandoned and were closed in November 2026. We'll use UTC and collect the entire discussion history for each report.
Set up a virtual environment, requirements.txt and a proper .gitignore
Lets start with a simple script that takes a change number as an argument and fetches the change details, messages and comments.save everything in a single JSON file for now without filtering anything.
Try it with 996822 and show me what the output looks like. Keep the implementation simple,we wll handle bulk downloading later.
````

## 18. Assistant update

````text
I’ll set up the Python environment and build a single-change fetcher, then run it on 996822 and check the saved JSON against the API responses. I’ll leave date and bot filtering for the bulk downloader.
````

## 19. Command · completed · exit 0

````text
pwd; ls -la; git status --short --branch; command -v python3; python3 --version; python3 -m pip --version; ls -la .. | head -40; git ls-files; git check-ignore -v .venv/ requirements.txt .gitignore 996822.json || true
````

## 20. Command · completed · exit 0

````text
python3 -m venv .venv && .venv/bin/python -m pip install requests && .venv/bin/python -m pip check
````

## 21. File edit · completed

````text
add $PROJECT/.gitignore
add $PROJECT/requirements.txt
add $PROJECT/fetch_change.py
````

## 22. Command · completed · exit 0

````text
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt && .venv/bin/python fetch_change.py 996822 && wc -c data/996822.json && jq '{keys:keys, detail:(.detail|{_number,project,subject,status,created,submitted,total_comment_count}), messages:(.messages|length), same_messages:(.messages==.detail.messages), comments:(.comments|map_values(length)), example:(.comments["nova/compute/claims.py"][3] | del(.author.email))}' data/996822.json; git status --short --ignored
````

## 23. Command · completed · exit 0

````text
.venv/bin/python fetch_change.py --help
.venv/bin/python fetch_change.py 0
.venv/bin/python fetch_change.py abc
jq -e '(.detail._number==996822) and (.messages|length==53) and (.detail.total_comment_count==([.comments[][]]|length)) and any(.messages[]; .author.tags[]? == "SERVICE_USER") and any(.comments[][]; .updated < "2026-11-01")' data/996822.json
jq '{detail:(.detail|{_number,project,status,submitted}),messages:[.messages[0]|{date,message,tag}],comments:{"nova/compute/claims.py":[.comments["nova/compute/claims.py"][3]|{patch_set,line,message,in_reply_to}]}}' data/996822.json
git check-ignore -v .venv/bin/python data/996822.json
````

## 24. Assistant update

````text
The run saved 53 messages and 15 comments, including July discussion and bot activity. Gerrit also includes the same messages inside `detail`. I kept both copies to preserve the full responses and will verify each section against its endpoint.
````

## 25. Command · completed · exit 0

````text
set -eo pipefail
for endpoint in detail messages comments; do
  printf '%s matches Gerrit: ' "$endpoint"
  curl -fsS --max-time 30 -H 'Accept: application/json' "https://review.opendev.org/changes/996822/$endpoint" | tail -n +2 | jq -e --slurpfile saved data/996822.json --arg name "$endpoint" '. == $saved[0][$name]'
done
git status --short
````

## 26. Assistant reply

````text
Set up the project and successfully tested it with **change #996822**. All three saved JSON sections match the original Gerrit API responses.

### Project structure

```text
Assignment-001/
├── .venv/
├── .gitignore
├── requirements.txt
├── fetch_change.py
└── data/
    └── 996822.json
```

- [fetch_change.py](./fetch_change.py) — Single-change downloader using `requests`.
- [requirements.txt](./requirements.txt) — Pinned dependency.
- [.gitignore](./.gitignore) — Excludes virtual environments, caches and downloaded data.
- [996822.json](./data/996822.json) — Complete downloaded response.

### How to run

```bash
source .venv/bin/activate
python fetch_change.py 996822
```

Output:

```text
Saved data/996822.json
```

### Sample results

| Field | Value |
|---|---|
| Change number | 996822 |
| Project | openstack/nova |
| Status | MERGED |
| Closed | 30 November 2026 |
| Messages | 53 |
| Published comments | 15 |
| JSON file size | 179 KB |

### JSON preview

Here's an abbreviated version of the actual output.

```json
{
  "detail": {
    "_number": 996822,
    "project": "openstack/nova",
    "status": "MERGED",
    "submitted": "2026-11-30 23:22:13.000000000"
  },
  "messages": [
    {
      "date": "2026-07-10 15:32:47.000000000",
      "message": "Uploaded patch set 1.",
      "tag": "autogenerated:gerrit:newPatchSet"
    }
  ],
  "comments": {
    "nova/compute/claims.py": [
      {
        "patch_set": 2,
        "line": 85,
        "message": "Done",
        "in_reply_to": "30095912_5a8f8003"
      }
    ]
  }
}
```

The actual file retains every returned field, including author information, bot messages, votes, timestamps and comment threads.

**One observation:** Gerrit's `/detail` endpoint already includes messages. I've preserved both copies for now, as requested.

The implementation remains simple, with basic error handling and no filtering, pagination or bulk downloading yet.
````

## 27. Prompt

````text
Okay since detail already includes messages we can skip that extra request if they're the same

Now lets get the list of all reports closed in november 2026. Maybe use a separate script for this and handle pagination as well

For merged reports use the submitted timestamp and for abandoned ones check the latest abandonment event in the messages. Make sure we're not missing anything because of the last updated date

Save the change numbers with some basic info in a csv for now. Also wanna see how many merged and abandoned reports we have

lets leave downloading the actual discussions for later
````

## 28. Assistant update

````text
I’ll check that the embedded messages match, then add a separate CSV exporter. I’ll use merge dates for merged changes and the latest abandonment event for currently abandoned changes, keeping December updates in scope.
````

## 29. Command · completed · exit 0

````text
pwd; git status --short --branch; ls -la; ls -lh data; cat fetch_change.py requirements.txt .gitignore; .venv/bin/python --version; jq '.detail.messages == .messages' data/996822.json
````

## 30. Command · completed · exit 0

````text
date -u; git ls-files; curl --max-time 50 -fsS --compressed -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:merged mergedafter:2026-11-01 mergedbefore:2026-12-01' -d 'n=500&S=0&o=SKIP_DIFFSTAT' -w '%{stderr}status=%{http_code} bytes=%{size_download} time=%{time_total}\n' | tail -n +2 | jq '{count:length,first:.[0],last:(.[-1]|[._number,.submitted,.updated,._more_changes]),last_update_dec:([.[]|select(.updated>="2026-12-01")]|length)}'
curl --max-time 50 -fsS --compressed -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:abandoned after:2026-11-01' -d 'n=100&S=0&o=MESSAGES&o=SKIP_DIFFSTAT' -w '%{stderr}status=%{http_code} bytes=%{size_download} time=%{time_total}\n' | tail -n +2 | jq '{count:length,first:(.[0]|[._number,.updated, .messages[-1].tag]),last:(.[-1]|[._number,.updated,._more_changes]),bad:([.[] | select(any(.messages[]; .tag=="autogenerated:gerrit:abandon")|not)]|length)}'
````

## 31. Command · completed · exit 0

````text
curl --max-time 50 -fsS --compressed -H 'Accept: application/json' -G 'https://review.opendev.org/changes/' --data-urlencode 'q=status:abandoned after:2026-11-01' -d 'n=200&S=0&o=MESSAGES&o=SKIP_DIFFSTAT' | tail -n +2 | jq -c '.[] | select(any(.messages[]; .tag=="autogenerated:gerrit:abandon")|not) | [._number,.created,.updated,.project,.status,(.messages|length),(.messages[-4:][]|[.date,.tag,.message[:120]])]'
````

## 32. Assistant update

````text
I found a change abandoned in 2015 that resurfaced in December 2026 after a new comment. Its old abandonment message has no event tag, so I’ll handle that format too and flag any change whose closure date can’t be verified.
````

## 33. File edit · completed

````text
update $PROJECT/fetch_change.py
add $PROJECT/gerrit.py
````

## 34. File edit · completed

````text
add $PROJECT/list_changes.py
````

## 35. Command · completed · exit 0

````text
git diff --check; git status --short; .venv/bin/python - <<'PY'
from unittest.mock import patch
from pathlib import Path
import json
from fetch_change import fetch_change
from list_changes import search_changes, closed_at

example = json.loads(Path('data/996822.json').read_text())
with patch("fetch_change.get_json", side_effect=[example["detail"], example["comments"]]) as get:
    data = fetch_change(996822)
    assert [c.args[1] for c in get.call_args_list] == ['/changes/996822/detail', '/changes/996822/comments']
    assert data["detail"]["messages"] == example["messages"]
    assert data["comments"] == example["comments"]
print('Verified two calls and all saved sample messages & comments.')
offsets = []
def api(session, path, params):
    offsets.append(params['S'])
    return {0:[{'_number':1},{'_number':2,'_more_changes':True}], 2:[{'_number':3}]}[params['S']]
with patch("list_changes.get_json", side_effect=api):
    assert [row['_number'] for row in search_changes(None, 'q')] == [1,2,3]
    assert offsets == [0,2]
print('Verified pagination on short pages.')
abandoned = {'status':'ABANDONED', 'messages':[
    {'tag':'autogenerated:gerrit:abandon','date':'2026-11-03'},
    {'tag':'autogenerated:gerrit:restore','date':'2026-10-29'},
    {'message':'Abandoned\n\nreason','date':'2026-10-28'},
    {'message':'Patch Set 1:\n\nAbandoned','date':'2026-12-01'}]}
assert closed_at(abandoned) == '2026-11-03'
assert closed_at(example['detail']) == example['detail']['submitted']
print('Verified repeated abandonment and merge timestamps.')
PY
````

## 36. Command · completed · exit 0

````text
time .venv/bin/python list_changes.py
````

## 37. Assistant update

````text
The exporter is paging through OpenDev now. It requests messages only for abandoned candidates to find their closing dates. I also verified that the single-change fetcher can use two requests and still return all 53 messages from the saved sample.
````

## 38. Command · completed · exit 0

````text
git status --short --ignored; git diff; cat list_changes.py gerrit.py; du -h data/closed_changes_2026_11.csv; head -3 data/closed_changes_2026_11.csv; tail -1 data/closed_changes_2026_11.csv; grep '^1016747,' data/closed_changes_2026_11.csv
````

## 39. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from unittest.mock import patch
from list_changes import collect_changes
fields = dict(created='2026-08-24',updated='2026-12-15',branch='master',project='example',subject='Example')
def merge(number, date):
    return dict(fields, _number=number,status='MERGED',submitted=date)
def abandon(number, *dates):
    return dict(fields,_number=number,status='ABANDONED',messages=[{'tag':'autogenerated:gerrit:abandon','date':d} for d in dates])
merged=[merge(1, '2026-11-01 00:00:00.000000000'),merge(2,'2026-12-01 00:00:00.000000000')]
abandoned=[abandon(3,'2026-11-30 23:59:59.999999999','2026-10-29'),abandon(4,'2026-11-20','2026-12-01'),abandon(5,'2026-10-31 23:59:59.000000000')]
with patch('list_changes.search_changes', side_effect=[merged,abandoned]):
    assert [r['change_number'] for r in collect_changes(None)] == [1,3]
print("UTC boundary tests passed.")
PY
````

## 40. Assistant update

````text
The CSV has 4,202 unique changes across 435 projects. It includes 22 November closures that were updated in December. A broader search confirmed all 3,554 merges, and I’m checking the abandonment dates against a second pass with different page sizes.
````

## 41. Command · completed · exit 0

````text
.venv/bin/python -u - <<'PY'
import csv, requests, json
from datetime import datetime
from collections import Counter
from pathlib import Path
with Path('data/closed_changes_2026_11.csv').open(newline='', encoding='utf-8') as src:
    rows = list(csv.DictReader(src))
saved = {int(r['change_number']):r for r in rows}
assert len(saved) == len(rows)
assert all(datetime(2026,11,1) <= datetime.fromisoformat(r['closed_utc']) < datetime(2026,12,1) for r in rows)
print('CSV unique status counts:', Counter(r['status'] for r in rows))
print('Later updates:', Counter(r['status'] for r in rows if r['updated_utc'] >= '2026-12-01'))
print('Projects:',len({r['project'] for r in rows}), 'first and last:', rows[0]['closed_utc'], rows[-1]['closed_utc'])
print('Boundary examples:', {n:saved.get(n,{}).get("closed_utc") for n in [996822,1008149,1018097,174941,1016670]})
print('Updated after November:', [(r['change_number'],r['closed_utc'],r['updated_utc']) for r in rows if r['status']=='ABANDONED' and r['updated_utc'] >= '2026-12-01'][:4])
session=requests.Session()
session.headers['Accept']='application/json'
def query(q,n,options):
    offset = 0
    while True:
        resp=session.get('https://review.opendev.org/changes/',params={'q':q,'n':n,'start':offset,'o':options},timeout=60)
        resp.raise_for_status()
        page=json.loads(resp.content.split(b'\n',1)[1])
        yield from page
        offset+=len(page)
        if not page or not page[-1].get('_more_changes'):
            print('Checked',offset,'candidates for',q)
            return
merged={}
abandoned=set()
for c in query('status:closed after:2026-11-01',400,['SKIP_DIFFSTAT']):
    if c['status']=='MERGED':
        if datetime.fromisoformat(c['submitted']).strftime('%Y-%m')=='2026-11':
            merged[c['_number']]=c['submitted']
    elif c['status']=='ABANDONED':
        abandoned.add(c['_number'])
assert merged=={n:row['closed_utc'] for n,row in saved.items() if row['status']=='MERGED'}
print('Independent merged check matched',len(merged),'entries. Abandoned candidates:',len(abandoned))
expected={}
multiple=legacy=excluded_after=0
checked=set()
for c in query('is:abandoned since:2026-11-01',160,['MESSAGES','SKIP_DIFFSTAT']):
    checked.add(c['_number'])
    events=[m for m in c['messages'] if m.get('tag')=='autogenerated:gerrit:abandon' or (not m.get('tag') and m['message'].splitlines()[:1]==['Abandoned'])]
    assert events,c['_number']
    event=max(events,key=lambda m:datetime.fromisoformat(m['date']))
    if not event.get('tag'):legacy+=1
    if len(events)>1:multiple+=1
    if datetime.fromisoformat(event['date']).strftime('%Y-%m')=='2026-11':
        expected[c['_number']]=event['date']
    elif c['updated'].startswith('2026-11'): excluded_after+=1
print('Latest event untagged:',legacy,'multiple events:',multiple,'non-November closures updated in November:',excluded_after)
assert checked==abandoned,(checked-abandoned,abandoned-checked)
assert expected=={n:row['closed_utc'] for n,row in saved.items() if row['status']=='ABANDONED'}
print('Independent abandonment check matched',len(expected),'entries.')
PY
````

## 42. Assistant reply

````text
Collected and verified **4,202 reports** closed in November 2026 across 435 OpenDev projects.

### Results

| Status | Reports |
|---|---:|
| Merged | 3,554 |
| Abandoned | 648 |
| **Total** | **4,202** |

[Open the generated CSV](./data/closed_changes_2026_11.csv)

### Date filtering and validation

- **Merged** — Used the `submitted` timestamp.
- **Abandoned** — Used the latest abandonment event from the message history.
- **Pagination** — Followed `_more_changes` until all results were retrieved.
- **Verification** — Independently checked the results using different queries and page sizes. Both counts matched exactly.

The results include **22 reports that would have been missed** by filtering on November's last-updated date.

### CSV columns

```text
change_number
project
branch
subject
status
created_utc
closed_utc
updated_utc
url
```

### Updated project structure

```text
Assignment-001/
├── .venv/
├── .gitignore
├── requirements.txt
├── gerrit.py
├── fetch_change.py
├── list_changes.py
└── data/
    ├── 996822.json
    └── closed_changes_2026_11.csv
```

- [gerrit.py](./gerrit.py) — Shared API request handling.
- [list_changes.py](./list_changes.py) — Pagination, closure-date filtering and CSV export.
- [fetch_change.py](./fetch_change.py) — Updated to use two requests instead of three. Messages are now accessible through `detail.messages`.

### Run the exporter again

```bash
source .venv/bin/activate
python list_changes.py
```

The export took approximately 27 seconds. The CSV contains metadata only. No bulk discussion files were downloaded.
````

## 43. Prompt

````text
4202 reports is quite a lot. Lets work on downloading the discussions now

Can we reuse the existing fetch_change function and have a separate script that reads the csv and downloads each report?

Keep individual json files for now. Also make sure if the script stops midway i can just run it again without downloading everything from scratch

Add some basic progress indication and retry failed requests. Don't wanna overload their server either

Lets try it with 10 reports first including both merged and abandoned ones and see how long it takes and how much space we're looking at
````

## 44. Assistant update

````text
I’ll check the current fetcher and CSV, then add a resumable downloader and run it on 10 reports covering both statuses. I’ll measure elapsed time and disk use, then rerun the sample to verify it skips completed files.
````

## 45. Command · completed · exit 0

````text
pwd; git status --short --branch; ls -la; ls -lh data | head -30; cat fetch_change.py gerrit.py list_changes.py requirements.txt .gitignore; head -n 12 data/closed_changes_2026_11.csv; .venv/bin/python --version
````

## 46. Assistant update

````text
The first 10 CSV rows happen to split evenly between merged and abandoned reports. I’ll use those rows as a fixed sample, so rerunning `--limit 10` checks the same files and won’t move on to the next 10.
````

## 47. File edit · completed

````text
update $PROJECT/fetch_change.py
````

## 48. File edit · completed

````text
add $PROJECT/download_changes.py
update $PROJECT/requirements.txt
````

## 49. Assistant update

````text
The sample run is underway, with one request at a time and a one-second pause before each endpoint call. I’ll test retries and interruption recovery locally so those checks don’t send extra traffic to OpenDev.
````

## 50. Command · failed · exit 1

````text
.venv/bin/python - <<'PY'
from unittest.mock import patch
from urllib3.response import HTTPResponse
from urllib3.connectionpool import HTTPSConnectionPool
from requests.exceptions import HTTPError, RetryError
from download_changes import DownloadSession

def check(statuses, expected_error=None):
    calls = []
    def reply(pool, conn, method, url, **kwargs):
        status = statuses[len(calls)]
        calls.append(status)
        return HTTPResponse(status=status, body=b'', headers={'Retry-After': '4'} if status == 429 else {})
    with DownloadSession() as session, patch.object(HTTPSConnectionPool, '_make_request', reply), patch('time.sleep') as pause:
        session.trust_env=False
        try:
            response = session.get('https://test.invalid/local-only', timeout=5)
            response.raise_for_status()
            assert expected_error is None
        except (HTTPError, RetryError) as exc:
            assert isinstance(exc,expected_error)
        assert calls == statuses, calls
        waits = [call.args[0] for call in pause.call_args_list]
        print('simulated responses:',calls, 'waits:', waits)
        return waits
assert check([429, 503, 200]) == [1,4,2.0]
check([404], HTTPError)
assert check([500]*4, RetryError)==[1,2.0,4.0]
PY
````

## 51. Command · completed · exit 0

````text
.venv/bin/python -m pip check && .venv/bin/python -c 'import urllib3; print(urllib3.__version__)' && .venv/bin/python download_changes.py --help && time .venv/bin/python download_changes.py --limit 10
````

## 52. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from io import BytesIO
from unittest.mock import patch
from urllib3.response import HTTPResponse
from urllib3.connectionpool import HTTPSConnectionPool
from requests.exceptions import HTTPError, RetryError
from download_changes import DownloadSession

def check(statuses, expected_error=None):
    calls = []
    def reply(pool, conn, method, url, **kwargs):
        status = statuses[len(calls)]
        calls.append(status)
        return HTTPResponse(status=status, body=BytesIO(b'{}'), preload_content=False, headers={'Retry-After': '4'} if status == 429 else {})
    with DownloadSession() as session, patch.object(HTTPSConnectionPool, '_make_request', reply), patch('time.sleep') as pause:
        session.trust_env=False
        try:
            response = session.get('https://test.invalid/local-only', timeout=5)
            response.raise_for_status()
            assert expected_error is None
        except (HTTPError, RetryError) as exc:
            assert isinstance(exc,expected_error)
        assert calls == statuses, calls
        waits = [call.args[0] for call in pause.call_args_list]
        print('simulated responses:',calls, 'waits:', waits)
        return waits
assert check([429, 503, 200]) == [1,4,2.0]
check([404], HTTPError)
assert check([500]*4, RetryError)==[1,2.0,4.0]
PY
time .venv/bin/python download_changes.py --limit 10
git diff --check; git status --short
````

## 53. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path
from download_changes import already_saved
import csv, json
base = Path('data')
with (base/'closed_changes_2026_11.csv').open(newline='') as stream:
    rows=list(csv.DictReader(stream))
totals=Counter(row['status'] for row in rows)
sizes,alloc=defaultdict(list),defaultdict(list)
messages,comments=Counter(),Counter()
for row in rows[:10]:
    number=int(row['change_number'])
    file=base/f'{number}.json'
    entry=json.loads(file.read_text())
    detail=entry['detail']
    status=detail['status']
    assert number == detail['_number'] and status==row['status']
    assert row['project']==detail['project'] and row['branch']==detail['branch']
    n=sum(len(group) for group in entry['comments'].values())
    assert n==detail.get('total_comment_count',0)
    assert already_saved(file,number)
    messages[status]+=len(detail['messages'])
    comments[status]+=n
    sizes[status].append(file.stat().st_size)
    alloc[status].append(file.stat().st_blocks*512)
    print(number, status, len(detail['messages']), 'messages',n,'comments',file.stat().st_size,'bytes')
for metric in [sizes,alloc]:
    print('Bytes per status:',{s:sum(values) for s,values in metric.items()})
    print('Sample total/estimated bytes weighted by status:',sum(map(sum,metric.values())),sum(totals[s]*mean(values) for s,values in metric.items()))
print('Messages, comments',messages,comments)
print('Valid reports saved including previous download:',sum(already_saved(base/f"{row['change_number']}.json",int(row['change_number'])) for row in rows))
print('Projected time in hours:',(len(rows)-11)*2.78/3600)
PY
````

## 54. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from download_changes import download, already_saved
from pathlib import Path
import tempfile
import json
from unittest.mock import patch
import requests

def result(n):
    return {'detail': {'_number':n, 'status':'MERGED','messages':[]}, 'comments':{}}
with tempfile.TemporaryDirectory() as temp:
    folder=Path(temp)
    csv=folder/'changes.csv'
    csv.write_text('change_number\n1\n2\n3\n4\n')
    with patch('download_changes.fetch_change',side_effect=[result(1),KeyboardInterrupt]) as get:
        try:
            download(csv)
        except KeyboardInterrupt:
            pass
        else:
            raise AssertionError
    first=folder/'1.json'
    before=first.stat().st_mtime_ns
    assert already_saved(first,1)
    assert not (folder/'2.json').exists()
    (folder/'2.json.part').write_text('{')
    (folder/'3.json').write_text('{')
    (folder/'4.json').write_text(json.dumps(result(99)))
    with patch('download_changes.fetch_change',side_effect=[result(2),requests.ConnectionError('test outage'),result(4)]) as get:
        try:
            download(csv)
        except SystemExit as exc:
            assert '3' in str(exc)
        else:
            raise AssertionError
        assert [c.args[0] for c in get.call_args_list]==[2,3,4]
    with patch('download_changes.fetch_change',return_value=result(3)) as get:
        download(csv)
        assert [c.args[0] for c in get.call_args_list]==[3]
    assert first.stat().st_mtime_ns==before
    assert all(already_saved(folder/f'{n}.json',n) for n in range(1,5))
    assert not list(folder.glob('*.part'))
print('Interruption, partial downloads, mismatched IDs, failures and resuming passed.')
PY
cat download_changes.py; git diff
````

## 55. Assistant update

````text
All 10 reports downloaded in 27.8 seconds, using 191.3 KiB of JSON. The rerun skipped all 10. I also simulated an interruption, a corrupt file, and a temporary connection failure, and verified that only unfinished reports were fetched again.
````

## 56. File edit · completed

````text
update $PROJECT/download_changes.py
````

## 57. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from io import BytesIO
from unittest.mock import patch
from urllib3.response import HTTPResponse
from urllib3.connectionpool import HTTPSConnectionPool
from requests.exceptions import HTTPError, RetryError
from download_changes import DownloadSession

def check(statuses, expected_error=None):
    calls = []
    def reply(pool, conn, method, url, **kwargs):
        status = statuses[len(calls)]
        calls.append(status)
        return HTTPResponse(status=status, body=BytesIO(b'{}'), preload_content=False, headers={'Retry-After': '4'} if status == 429 else {})
    with DownloadSession() as session, patch.object(HTTPSConnectionPool, '_make_request', reply), patch('time.sleep') as pause:
        session.trust_env=False
        try:
            response = session.get('https://test.invalid/local-only', timeout=5)
            response.raise_for_status()
            assert expected_error is None
        except (HTTPError, RetryError) as exc:
            assert isinstance(exc,expected_error)
        assert calls == statuses, calls
        waits = [call.args[0] for call in pause.call_args_list]
        print('simulated responses:',calls, 'waits:', waits)
        return waits
assert check([429, 503, 200]) == [1,4,2.0]
check([404], HTTPError)
assert check([500]*4, HTTPError)==[1,2.0,4.0]
from download_changes import download, already_saved
from pathlib import Path
import tempfile
import json
from unittest.mock import patch
import requests

def result(n):
    return {'detail': {'_number':n, 'status':'MERGED','messages':[]}, 'comments':{}}
with tempfile.TemporaryDirectory() as temp:
    folder=Path(temp)
    csv=folder/'changes.csv'
    csv.write_text('change_number\n1\n2\n3\n4\n')
    with patch('download_changes.fetch_change',side_effect=[result(1),KeyboardInterrupt]) as get:
        try:
            download(csv)
        except KeyboardInterrupt:
            pass
        else:
            raise AssertionError
    first=folder/'1.json'
    before=first.stat().st_mtime_ns
    assert already_saved(first,1)
    assert not (folder/'2.json').exists()
    (folder/'2.json.part').write_text('{')
    (folder/'3.json').write_text('{')
    (folder/'4.json').write_text(json.dumps(result(99)))
    with patch('download_changes.fetch_change',side_effect=[result(2),requests.ConnectionError('test outage'),result(4)]) as get:
        try:
            download(csv)
        except SystemExit as exc:
            assert '3' in str(exc)
        else:
            raise AssertionError
        assert [c.args[0] for c in get.call_args_list]==[2,3,4]
    with patch('download_changes.fetch_change',return_value=result(3)) as get:
        download(csv)
        assert [c.args[0] for c in get.call_args_list]==[3]
    assert first.stat().st_mtime_ns==before
    assert all(already_saved(folder/f'{n}.json',n) for n in range(1,5))
    assert not list(folder.glob('*.part'))
print('Interruption, partial downloads, mismatched IDs, failures and resuming passed.')

with tempfile.TemporaryDirectory() as temp:
    csv=Path(temp)/'changes.csv'
    csv.write_text('change_number\n1\n2\n')
    def rate_limit(*args,**kwargs):
        return HTTPResponse(status=429, body=BytesIO(b'{}'), preload_content=False, headers={'Retry-After':'5'})
    with patch.object(HTTPSConnectionPool, '_make_request',side_effect=rate_limit) as mock, patch('time.sleep'):
        try:
            download(csv)
        except SystemExit as error:
            print(str(error))
            assert "rate limiting" in str(error)
        else:
            raise AssertionError
        assert mock.call_count==4
print('Simulated persistent 429 stopped after 3 retries without starting the second report.')
PY
.venv/bin/python download_changes.py --limit 10; git diff --check; git status --short; ls -lah data
````

## 58. Assistant reply

````text
Implemented [download_changes.py](./download_changes.py), reusing the existing `fetch_change()` function, and successfully tested it with 10 reports.

## Test results

| Metric | Result |
|---|---:|
| Merged reports | 5 |
| Abandoned reports | 5 |
| Successful downloads | 10 |
| Failed downloads | 0 |
| Total messages | 96 |
| Published comments | 7 |
| Download time | 27.8 seconds |
| Total JSON size | 191.3 KiB |
| Average time per report | 2.78 seconds |

All individual JSON files are saved in [data/](./data/).

## Estimated full download

| Metric | Estimate |
|---|---:|
| Total reports | 4,202 |
| Download time | ~3 hours 15 minutes |
| JSON storage | ~86 MB |

These are rough projections. The sample contains relatively short discussions, while our earlier report `996822` alone occupied 179 KiB. I'd allow a few hundred MB of free space.

## Features implemented

- **Resumable downloads** — Validates existing JSON files and skips completed reports.
- **Automatic retries** — Up to three retries for transient failures, with exponential backoff.
- **Rate limiting** — Sequential requests with a one-second pause before each request. Respects server-provided retry delays.
- **Safe file writes** — Uses temporary files to prevent interrupted downloads from being mistaken for completed ones.
- **Progress indication** — Displays the change number, status and file size.
- **Failure handling** — Reports failed changes and allows retrying them on the next run.

I tested interruption recovery, corrupted files, temporary failures and persistent rate limiting.

## How to run

Activate the virtual environment and run the sample.

```bash
source .venv/bin/activate
python download_changes.py --limit 10
```

Example output from the actual run:

```text
[1/10] 1013413 ABANDONED saved (4.9 KiB)
[2/10] 1012946 ABANDONED saved (15.0 KiB)
[3/10] 1013426 MERGED saved (18.0 KiB)
...
[10/10] 1007824 ABANDONED saved (10.0 KiB)

Saved 10, skipped 0, failed 0 in 27.8s
New files: 195,914 bytes
```

Running the same command again confirmed that resume works.

```text
Saved 0, skipped 10, failed 0 in 0.0s
New files: 0 bytes
```

When we're ready for the complete dataset, the command is simply:

```bash
python download_changes.py
```

**The full download hasn't been started.** We currently have 11 reports saved, including the earlier sample, leaving 4,191 remaining.
````

## 59. Prompt

````text
Okay looks good. Lets start downloading all the reports now

Can you run it in the background and save the progress in a log file so i can check occasionally how far its gotten. Also make sure my mac doesn't go to sleep while its downloading

We can work on other stuff in the meantime so don't wait for the whole download to finish
````

## 60. Assistant update

````text
I’ll start the full download as a background job, log progress to a file, and use macOS `caffeinate` to keep the Mac awake while it runs. I’ll verify that the job is downloading and the sleep prevention is active, then leave it running.
````

## 61. Command · completed · exit 0

````text
pwd; uname -s; id -u; command -v caffeinate; command -v launchctl; command -v pmset; date; ls -lah; ls -l data | head -18; git status --short --branch; wc -l data/closed_changes_2026_11.csv; cat download_changes.py; pgrep -fl 'download_changes[.]py|[c]affeinate' || true; df -h .; pmset -g batt; launchctl print gui/$(id -u) | head -12
````

## 62. Command · completed · exit 0

````text
/usr/bin/man caffeinate | /usr/bin/col -bx | head -75; /bin/launchctl help submit 2>&1 | head -35; test -e data/download.log && tail -n 3 data/download.log || true; pmset -g assertions | head -16
````

## 63. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from datetime import datetime
from pathlib import Path
import subprocess, sys
log_path = Path('data/download.log')
with log_path.open('a', encoding='utf-8') as log:
    print(f"Full OpenDev download started {datetime.now().astimezone().isoformat(timespec='seconds')}", file=log, flush=True)
    job = subprocess.Popen(
        ['/usr/bin/nohup', '/usr/bin/caffeinate', '-i', sys.executable, '-u', 'download_changes.py'],
        stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
        start_new_session=True, close_fds=True,
    )
    print('Started PID', job.pid, 'logging to', log_path.absolute())
PY
````

## 64. Command · completed · exit 0

````text
ps -o pid,ppid,pgid,etime,stat,command -p 75340; pgrep -fl '[c]affeinate'; pmset -g assertions | grep -i -A 2 'caffeinate'; tail -n 14 data/download.log; ls -lh data/1013022.json
````

## 65. Command · completed · exit 0

````text
tail -n 3 data/download.log; ps -o pid,ppid,etime,stat -p 75340,75341; pmset -g batt
````

## 66. Assistant reply

````text
The full download is **running in the background**. I've verified that new JSON files are being saved and macOS sleep prevention is active.

| Detail | Status |
|---|---|
| Total reports | 4,202 |
| Estimated duration | ~3 hours 15 minutes |
| Process ID | 75340 |
| Sleep prevention | Active via `caffeinate` |

### Check progress

Open the [download log](./data/download.log) or run this from the project directory:

```bash
tail -f data/download.log
```

Press `Ctrl+C` to stop watching the log. The download will continue.

**Your Mac is currently on battery at 59%.** I'd recommend plugging it in and keeping the lid open. The display can turn off normally, and sleep prevention will automatically end when the downloader exits.

We're free to work on other things in the meantime.
````

## 67. Prompt

````text
While thats downloading lets look into how we should actually count the review comments

I noticed some reports have discussions in the messages even when the comments section is empty. Also some messages just mention how many comments were made so we might end up double counting

Can you go through a few of the downloaded reports and see what different types of messages and comments we have?

We need to figure out what to include and exclude, especially bot messages, votes, author replies and system generated stuff

Show me some actual examples from the data and suggest a consistent way to count them. No need to write any scripts yet
````

## 68. Assistant update

````text
I’ll inspect the downloaded JSON files for examples of standalone discussion, comment summaries, votes, bots, and author replies. I’ll compare the message and comment IDs to see where double counting happens, using read-only queries and leaving the downloader running.
````

## 69. Command · completed · exit 0

````text
pwd; tail -n 4 data/download.log; find data -name '*.json' | wc -l; command -v jq; jq -r '[.detail._number,.detail.project,.detail.status,.detail.owner._account_id, (.detail.messages|length),([.comments[][]]|length),([.detail.messages[]|select(.tag == null and (.author.tags // [] | index("SERVICE_USER")|not))]|length),.detail.subject] | @tsv' data/*.json | head -55; git status --short
````

## 70. Command · completed · exit 0

````text
jq -r '.detail as $d | .comments as $cs | ([.comments[][]]|length) as $n | ($d.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not)) | . as $m | [$d._number,$n,._revision_number, .author.name, (if .author._account_id==$d.owner._account_id then "OWN" else "rev" end), ([$cs[][] | select(.change_message_id==$m.id)] | length), .message[:170]]|@tsv)' data/*.json | head -170
````

## 71. Command · completed · exit 0

````text
jq -r '.detail as $d | "\n\($d._number) \($d.project) owner=\($d.owner.name) (\($d.owner._account_id))", (.comments | to_entries[] | .key as $path | .value[] | [$path, .line, .patch_set,.author.name,.author._account_id, (.author.tags//[]|join(",")),.tag, .id, .in_reply_to,.change_message_id[:8],.message[:165]] | @tsv)' data/{1011510,1011357,1012674,1013426,1013406,1013022,1003202,1013010,1010967,1009388,1013045}.json
jq -r '.detail as $d|.detail.messages[]|[$d._number,.id[:8],.author.name,.author._account_id,.author.username,(.author.tags//[]|join(",")),.tag,.message[:115]]|@tsv' data/{1013022,1011510,1013426,1012674,1003202}.json
````

## 72. Command · completed · exit 0

````text
tail -2 data/download.log
jq -r '.detail as $d | select((.comments|length)==0) | .detail.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471 and (.message|contains("\n"))) | [$d._number,$d.project,.author.name, (if .author._account_id==$d.owner._account_id then "owner" else "reviewer" end),.message[:345]]|@tsv' data/*.json 
jq -r '.detail as $d| .detail.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471 and (.message|test("\\([0-9]+ comments?\\)") and (test("\\n\\n\\([0-9]+ comments?\\)$")|not)))|[$d._number,.author.name,.message[:260]]|@tsv' data/*.json
jq -r '.detail as $d| .comments|to_entries[] | .key as $k|.value[] | select(.line==null and $k!="/PATCHSET_LEVEL" or $k=="/COMMIT_MSG" or .author.tags!=null) | [$d._number,$k,.line,.author.name,.message[:95]]|@tsv' data/*.json | head -20
````

## 73. Command · completed · exit 0

````text
jq -r '.detail as $d | "\n\($d._number) \($d.project) owner=\($d.owner.name) (\($d.owner._account_id))", ($d.messages[]|[.id[:8],.author.name,.tag,.message[:100]]|@tsv), (.comments | to_entries[] | .key as $path | .value[] | [$path, .line, .patch_set,.author.name, .id, .in_reply_to,.change_message_id[:8],.message[:175]] | @tsv)' data/{1013458,1009388,1011357}.json
jq -r '.comments["deliverables/gazpacho/keystonemiddleware.yaml"] | .[] | select(.in_reply_to) | [.id,.updated,.unresolved,.message] | @tsv' data/1013045.json
jq -r '[(.messages==.detail.messages),(.detail.messages|length)]' data/996822.json
jq -r '.detail as $d | .detail.messages[]|.tag//"UNTAGGED"' data/*.json | sort | uniq -c |sort -nr
````

## 74. Command · completed · exit 0

````text
tail -n 3 data/download.log
jq -r '.detail as $d | ($d.messages[]) | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471 and (.message|contains("\n")) and (.message|test("\\([0-9]+ comments?\\)")|not)) | [$d._number, $d.total_comment_count,$d.project,.author.name, (if .author._account_id==$d.owner._account_id then "owner" else "reviewer" end),.message[:155]] | @tsv' data/*.json | grep -v -E '^(996822|1013406|1013426|1013427)'
jq -r 'select(.detail._number==1013426)|.detail.messages[]|select(.author._account_id==38903)|.message' data/1013426.json
jq -r '.detail as $d | .comments as $cs | [ $d._number, ($d.messages | length), ([$cs[][]]|length), ([$cs[][]|select(.author._account_id==$d.owner._account_id)]|length), ([$cs[][] | .change_message_id] | unique|length), ([$d.messages[] | select(.message|test("\\([0-9]+ comments?\\)"))]|length)] | @tsv' data/{1013426,1013022,1011510,1003202,1012674,1011357,1009388,1010706,1013045}.json
````

## 75. Command · completed · exit 0

````text
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -s '{
 reports:length, empty:([.[]|select(.comments=={})]|length),
 timeline_messages:([.[].detail.messages[]]|length),
 comment_objects:([.[].comments[][]]|length),
 comments_from_owner:([.[]|.detail.owner._account_id as $owner |.comments[][]|select(.author._account_id==$owner)]|length),
 summary_messages:([.[].detail.messages[]|select(.message|test("\\([0-9]+ comments?\\)"))]|length),
 sum_of_numbers_in_summaries:([.[].detail.messages[]| .message|capture("\\((?<num>[0-9]+) comments?\\)").num|tonumber]|add),
 comments_linked_to_summary:([.[]| [.detail.messages[]|select(.message|test("\\([0-9]+ comments?\\)"))|.id] as $ids|.comments[][]|.change_message_id as $id |select($ids|index($id))]|length),
 patchset:([.[]|.comments["/PATCHSET_LEVEL"][]?]|length)
}'
jq -r '.detail as $d|.comments as $cs| [$d._number,$d.owner.name, ([$cs[][]|.author.name]|unique|join(",")),([$cs[][]|select(.in_reply_to)|.author.name]|join(","))]|@tsv' data/1013045.json
jq -r '.detail.messages[]|select(.tag==null and (.author._account_id==10342))|[.id,.message]|@tsv' data/1003202.json
jq -r '.comments[][]|[.id,.change_message_id,.message[:112]]|@tsv' data/1003202.json
````

## 76. Assistant update

````text
In the first 50 reports, all 74 structured comments linked to 55 timeline summaries. The numbers in those summaries also added up to 74. I found bot comments on source lines and human replies outside the thread links too, so I’m checking how those cases affect the count.
````

## 77. Command · completed · exit 0

````text
tail -n 5 data/download.log; jq -r '.detail as $d | select((.comments|length)==0) | .detail.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471 and .author._account_id!=38903 and (.message|contains("\n"))) | [$d._number,$d.project,.author.name, (if .author._account_id==$d.owner._account_id then "owner" else "reviewer" end),.message[:220]]|@tsv' data/*.json | head -22
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d | .comments | to_entries[] | .key as $path | .value[] | [$d._number,(if .author._account_id==$d.owner._account_id then "OWNER" else "other" end),.author.name, (if .in_reply_to then "reply" else "top" end),$path[:16],.message[:72]]|@tsv'
````

## 78. Command · completed · exit 0

````text
jq -r '.comments["/PATCHSET_LEVEL"][]|[.author.name,.id,.in_reply_to,.message[:150]]|@tsv' data/991103.json
jq -r '.detail as $d | select((.comments|length)==0) | .detail.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471 and .author._account_id!=38903 and (.message|contains("\n"))) | [$d._number,$d.project,.author.name, .message[:130]]|@tsv' data/*.json | head -12
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d | .comments as $cs | $d.messages[] | select(.message|test("\\([0-9]+ comments?\\)"))| .id as $id | ( .message|capture("\\((?<num>[0-9]+) comments?\\)").num|tonumber) as $n | select($n!=([$cs[][] | select(.change_message_id==$id)]|length))|[$d._number,.message[:90]]|@tsv'
tail -n 1 data/download.log
````

## 79. Assistant reply

````text
I inspected the first **50 downloaded reports**, along with our earlier sample #996822. You're right about both issues. Counting only `comments` misses discussion, while combining everything from `comments` and `messages` inflates the count.

## 1. What I found

| Observation | Count |
|---|---:|
| Reports inspected in the sample | 50 |
| Reports with an empty `comments` section | 26 |
| Total timeline messages | 481 |
| Published comment objects | 74 |
| Patch-set-level comments | 36 |
| File and inline comments | 38 |
| Comments written by change owners | 30 |
| Timeline messages announcing comment counts | 55 |

Interestingly, those 55 announcement messages mentioned exactly **74 comments**, and every one matched its corresponding comment objects through `change_message_id`.

That gives us a reliable way to avoid double counting.

## 2. Different types of review activity

### A. Inline code review comments — Include

[Report #1011510](./data/1011510.json) — `openstack/masakari-dashboard`

**Reviewer:** Takashi Kajinami  
**File:** `masakaridashboard/test/test_dashboard.py`

Line 30:

> To make it explicit this is mock, I suggest mock_enabled as its name.

Line 43:

> Can we assert the call of is_service_enabled ?

These are two distinct review comments. Both should count, even though they were submitted together.

### B. Patch-set-level comments — Include

[Report #1013010](./data/1013010.json) — `openstack/mistral-tempest-plugin`

Under the `/PATCHSET_LEVEL` key, Thomas Goirand wrote:

> Thanks a lot for writing this patch, this is very useful indeed, as 6 of my patches are currently blocked by wiki.openstack.org being down.

These are general comments about the change without a specific file or line.

We should collect them alongside inline comments.

### C. Discussion appearing only in messages — Include

[Report #1013022](./data/1013022.json) — `openstack/mistral-tempest-plugin`

Arnaud Morin wrote:

> Patch Set 1:
>
> that looks good to me, thanks, do you wish to update the commit message to remove the `wip:`?

This exists only in `detail.messages`. The sole published comment in the `comments` section was written by the change owner.

Counting only `comments` would miss the reviewer's feedback entirely.

I also found [report #1013426](./data/1013426.json), which has an empty `comments` section and three detailed review messages from an account called Archon Spren. Its automation status needs verification before classifying those as human reviews.

### D. Comment-count summaries — Exclude

[Report #1003202](./data/1003202.json) — `openstack/ironic`

Jay Faulkner submitted:

```text
Patch Set 2: Code-Review-1

(2 comments)
```

The actual comments are stored separately.

| Location | Comment |
|---|---|
| `/PATCHSET_LEVEL` | Comment here is valid for downstream patches as well. |
| `ironic/api/controllers/v1/port.py`, line 450 | These are applying a universal schema to an endpoint that has multiple different microversions. |

Both comment objects reference the message ID beginning with `305d28f4`.

**Correct count = 2.**

We should remove the summary text and retain any independently written feedback accompanying it.

### E. Vote-only messages — Exclude

[Report #1010706](./data/1010706.json)

```text
Patch Set 1: Code-Review+2
```

```text
Patch Set 1: Workflow+1
```

Other examples include:

```text
Patch Set 2: -Code-Review
Patch Set 1: Code-Review+2 Workflow+1
Patch Set 2: Backport-Candidate+1
```

These represent review decisions. I'd preserve votes as separate metadata.

If a message contains both a vote and written feedback, remove the vote header and count the remaining feedback once.

### F. Author replies — Count separately

[Report #1011357](./data/1011357.json) — `openstack/python-openstackclient`

**Reviewer — Stephen Finucane**

> Do you want to add a `versionchanged` / `versionadded` directive indicating when these were moved in-tree?

**Author — melanie witt**

> Done

Both are valid contributions to the discussion, but only the first represents feedback received from a reviewer.

We can identify authors by comparing:

```text
comment.author._account_id
detail.owner._account_id
```

This is more reliable than comparing names.

### G. Reviewer follow-up replies — Include

[Report #991103](./data/991103.json) — `starlingx/integ`

A reviewer initially wrote:

> The package name also needs to be deleted from the *pkg_dirs* files and *iso_image* files in the repo.

The same reviewer subsequently replied:

> Found only one instance left behind:

This provides additional feedback and should count separately.

**We shouldn't exclude every comment containing `in_reply_to`.** Reviewers also participate in threads.

### H. Bot comments — Exclude

[Report #1012674](./data/1012674.json) contains two actual inline comments from Zuul.

Both say:

> Job dib-devstack-functional-openstack-fedora-39-containerfile-src not defined

They have different tags.

```text
autogenerated:zuul:check
autogenerated:zuul:check-arm64
```

This report has two published comments, but **zero human review comments**.

I also found that bot identification requires multiple signals.

| Account | Account ID | `SERVICE_USER` | Automated tag |
|---|---:|---|---|
| Zuul | 22348 | Yes | Yes |
| Quobyte CI | 14384 | Yes | No |
| Software Factory CI | 26471 | No | No |
| openstack lightbits | 34420 | No | Yes |

Software Factory CI is particularly interesting because it posts messages like:

```text
Patch Set 2: Code-Review+1

Build succeeded (check pipeline).
```

Checking only account tags or message tags would miss this bot.

I'd maintain a verified list of bot account IDs alongside tag-based detection and flag uncertain accounts for inspection.

### I. System-generated messages — Exclude

Examples from the downloaded reports:

```text
Uploaded patch set 1.
Change has been successfully merged
Set Work In Progress
Set Ready For Review
Hashtag added: ironic-week-prio
This change is ready for review.
```

These generally have tags beginning with `autogenerated:gerrit:`.

Abandonment reasons can contain useful human-written explanations. I'd preserve those separately as closure metadata.

### J. CI commands written by humans — Exclude

[Report #1012795](./data/1012795.json)

> recheck: pep8 internal error

[Report #1013135](./data/1013135.json)

> recheck permissionerror

These are human-written and can even appear inside `/PATCHSET_LEVEL`, but they are operational requests to CI. I'd exclude command-only posts while retaining any independent review feedback.

## 3. Recommended counting rules

I'd use the following classification consistently.

| Activity | Review count | Separate category |
|---|:---:|---|
| Human reviewer inline feedback | ✅ | Inline |
| Human reviewer file comments | ✅ | File |
| Patch-set-level feedback | ✅ | General |
| Standalone reviewer message | ✅ | General |
| Reviewer follow-up reply | ✅ | Reviewer reply |
| Vote accompanied by feedback | ✅ Once | General |
| Author explanation or reply | ❌ | Author comment |
| Pure acknowledgement, such as `Thanks` or `LGTM` | ❌ | Acknowledgement |
| Vote only | ❌ | Vote |
| Comment-count summary | ❌ | Summary |
| CI command | ❌ | Operational |
| Bot comment | ❌ | Automated |
| System-generated message | ❌ | System |
| Uncertain automation status | Pending | Needs verification |

For acknowledgements, I'd exclude only messages consisting entirely of an acknowledgement. A message beginning with "Thanks" and continuing with technical feedback should still count.

## 4. Applying these rules to actual reports

Here's how the proposed classification works on some manually inspected examples.

| Report | Raw messages | Raw comments | Reviewer feedback | Author comments | Reviewer acknowledgements |
|---|---:|---:|---:|---:|---:|
| [1011510](./data/1011510.json) | 12 | 12 | 5 | 6 | 1 |
| [1011357](./data/1011357.json) | 15 | 6 | 3 | 3 | 0 |
| [1003202](./data/1003202.json) | 14 | 2 | 2 | 0 | 0 |
| [1013022](./data/1013022.json) | 6 | 1 | 1 | 1 | 0 |
| [1012674](./data/1012674.json) | 12 | 2 | 0 | 0 | 0 |
| [1010706](./data/1010706.json) | 8 | 0 | 0 | 0 | 0 |

This demonstrates how significantly the raw counts can differ from actual review activity.

## 5. How to avoid double counting

We should use three identifiers available in the JSON.

| Field | Purpose |
|---|---|
| `id` | Identifies an individual comment or message |
| `change_message_id` | Links a published comment to its timeline message |
| `in_reply_to` | Links a reply to its parent comment |

The processing approach would be:

```text
Read individual report
        │
        ├── comments
        │     ├── Inline and file comments
        │     └── Patch-set-level comments
        │
        └── detail.messages
              ├── Remove vote headers
              ├── Remove comment-count summaries
              └── Retain independently written text
                         │
                         ▼
              Classify bots and system events
                         │
                         ▼
              Identify authors and reviewers
                         │
                         ▼
              Deduplicate using record IDs
                         │
                         ▼
              Calculate separate counts
```

We should avoid deduplicating solely by text. In report #1011510, the author wrote `Done` five times in response to five different suggestions. Those are distinct replies.

## 6. What I recommend storing eventually

Instead of keeping just one comment count per report, I'd preserve several measurements.

| CSV column | Meaning |
|---|---|
| `review_comment_count` | Human reviewer feedback, including follow-ups |
| `inline_comment_count` | Reviewer feedback attached to code or files |
| `general_comment_count` | Reviewer feedback about the overall change |
| `reviewer_reply_count` | Reviewer follow-ups within threads |
| `author_comment_count` | Change owner's contributions |
| `acknowledgement_count` | Short acknowledgements |
| `bot_comment_count` | Automated comments and messages |
| `review_thread_count` | Distinct discussion threads |
| `unique_reviewer_count` | Distinct human reviewers providing feedback |

Some of these are overlapping measurements, so we wouldn't sum all the columns together.

**My recommendation is to use `review_comment_count` as our primary metric**, with author contributions, acknowledgements and thread counts available for additional analysis. This lets us measure both the amount of feedback a change received and the discussion it generated.

No scripts have been written for this analysis. The background download is still running.
````

## 80. Prompt

````text
Yeah this approach makes sense. Lets go with review_comment_count as our primary metric and keep the other counts separately like you suggested

Write a separate python script for cleaning and classifying the comments. Make sure we're handling both messages and comments without double counting anything

I'd also like to keep track of why a particular comment was included or excluded so we can verify the classification later. Flag anything uncertain instead of making assumptions

Generate one csv with the individual classified comments and another with the aggregated counts per report. Make sure reports with zero review comments are included too

Lets test it on those same 50 reports for now and compare the results with the examples you manually checked earlier. Don't touch the raw json files or interrupt the download
````

## 81. Assistant update

````text
I’ll use the first 50 rows of the November CSV to match the earlier sample, then build a separate classifier that reads the JSONs and writes two new CSVs. I’ll check the counts against all six hand-reviewed examples and make sure every decision has a reason.
````

## 82. Command · completed · exit 0

````text
pwd; git status --short --branch; ls -la; head -n 3 data/download.log; sed -n '48,52p' data/download.log; tail -n 3 data/download.log; ls data/*.csv; cat list_changes.py; .venv/bin/python --version; find . -name AGENTS.md -not -path './.venv/*'
````

## 83. Command · completed · exit 0

````text
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d | $d.messages[] | select(.tag==null and (.author.tags//[]|index("SERVICE_USER")|not) and .author._account_id!=26471) | [$d._number, (if .author._account_id==$d.owner._account_id then "OWN" else "R" end),.author._account_id,.message[:95]] | @tsv'
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d|.comments | to_entries[] | .key as $path | .value[] | select(.author._account_id!=$d.owner._account_id) | [$d._number,.author.name, (if .in_reply_to then "reply" else "-" end), $path[:12],.message[:210]] | @tsv'
````

## 84. Command · completed · exit 0

````text
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d | .comments | to_entries[] | .key as $path | .value[] | select(.author._account_id==$d.owner._account_id) | [$d._number,.author.name,.patch_set,.in_reply_to,.message[:155]] | @tsv'
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d|.detail.messages[]|select(.tag!=null)|.tag' | sort | uniq -c
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d|.detail.messages[]|select(.tag==null and (.message|contains("Build")))|[.author.name,.author._account_id,.author.tags[0]]|@tsv' | sort |uniq -c
jq '.comments["/PATCHSET_LEVEL"],.detail.messages[]|select(type=="object" and .author._account_id==11583)' data/1013458.json
````

## 85. Command · completed · exit 0

````text
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs shasum -a 256
````

## 86. Assistant update

````text
I confirmed the sample has the same 481 messages and 74 comments as before. The individual CSV will keep every record, including excluded ones, with its original text, cleaned text, decision, and reason. Uncertain records will stay out of the primary count.
````

## 87. File edit · completed

````text
add $PROJECT/classify_comments.py
````

## 88. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 89. Command · completed · exit 0

````text
.venv/bin/python classify_comments.py --limit 50 && .venv/bin/python - <<'PY'
import csv,collections
with open('data/analysis/first_50/classified_comments.csv') as file:
 rows=list(csv.DictReader(file))
print(len(rows),collections.Counter(row["category"] for row in rows))
for row in rows:
 if row['decision']!='excluded':
  print(row['change_number'],row['category'],row['reason'],repr(row['clean_text'][:75]))
PY
head -1 data/analysis/first_50/report_counts.csv; grep -E '^(1011510|1011357|1003202|1013022|1012674|1010706),' data/analysis/first_50/report_counts.csv; tail -2 data/download.log; git status --short
````

## 90. Assistant update

````text
The first run classified 555 records and retained all 50 reports. It found 30 review comments and flagged 11 records for inspection. The six examples match the earlier counts so far. I’ll verify those comparisons automatically and test how the script handles duplicates, mixed messages, and missing downloads.
````

## 91. Command · failed · exit 1

````text
cat classify_comments.py; .venv/bin/python - <<'PY'
import csv
from collections import Counter
with open('data/analysis/first_50/classified_comments.csv', newline='') as f:
 r=list(csv.DictReader(f))
for row in r:
 if row['category'] in ['acknowledgement','operational'] or (row['category']=='summary' and row['ready_notice']=='True'):
  print(row['change_number'],row['category'], repr(row['raw_text'][:125]))
print(Counter(row['scope'] for row in r if row['category']=='review'))
PY
command -v black; command -v ruff
````

## 92. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 93. Command · completed · exit 0

````text
.venv/bin/python classify_comments.py --limit 50; git status --short; tail -n 2 data/download.log; .venv/bin/python - <<'PY'
import csv,collections
with open("data/analysis/first_50/report_counts.csv") as f:
 r = list(csv.DictReader(f))
print({k:sum(int(a[k]) for a in r) for k in r[0].keys() if k.endswith('_count')})
print('uncertain',[(a['change_number'],a['review_comment_count'],a['uncertain_count']) for a in r if int(a['uncertain_count'])])
PY
````

## 94. File edit · completed

````text
add $PROJECT/test_classify_comments.py
````

## 95. Command · completed · exit 0

````text
.venv/bin/python -m unittest -v test_classify_comments; git status --short; ls -lh data/analysis/first_50/
````

## 96. Assistant update

````text
The tests passed for mixed vote-and-feedback messages, duplicate IDs, out-of-order replies, and missing files. Nine of the 11 flagged records came from the account whose automation status we couldn’t verify. The other two are a possible repeat and a short “yes !” reply.
````

## 97. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
from collections import Counter, defaultdict
import csv, json, re
data = Path('data')
out = data/'analysis/first_50'
def read(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
manifest = read(data/'closed_changes_2026_11.csv')[:50]
counts = read(out/'report_counts.csv')
audit = read(out/'classified_comments.csv')
first50 = [m.group(1) for line in (data/'download.log').read_text().splitlines() if (m:=re.match(r'^\[\d+/4202\] (\d+)', line))][:50]
assert first50==[r['change_number'] for r in manifest]==[r['change_number'] for r in counts]
assert len(counts)==len(set(first50))==50 and len(audit)==555
assert all(r['decision'] in {'included','excluded','uncertain'} and r['reason'].strip() for r in audit)
grouped=defaultdict(list)
for r in audit:grouped[r['change_number']].append(r)
expected={'1011510':(5,6,1),'1011357':(3,3,0),'1003202':(2,0,0),'1013022':(1,1,0),'1012674':(0,0,0),'1010706':(0,0,0)}
summaries = 0
for agg in counts:
    n=agg['change_number']
    raw=json.loads((data/f'{n}.json').read_text())
    msg=raw['detail']['messages']
    cmt=[c for group in raw['comments'].values() for c in group]
    rows=grouped[n]
    assert Counter((s,x['id'],x['message']) for s,items in [('message',msg),('comment',cmt)] for x in items)==Counter((r['source'],r['record_id'],r['raw_text']) for r in rows),n
    reviews=[r for r in rows if r['decision']=='included']
    assert len(reviews)==len(set((r['source'],r['record_id']) for r in reviews))==int(agg['review_comment_count'])==int(agg['inline_comment_count'])+int(agg['general_comment_count'])
    assert all(r['clean_text'] and r['author_id']!=r['owner_id'] and not r['tag'].startswith('autogenerated:') and r['author_id'] not in {'38903','22348','26471','14384','34420'} for r in reviews)
    assert len(reviews)+sum(int(agg[key]) for key in ('bot_comment_count','system_event_count','vote_only_count','summary_count','operational_count','author_comment_count','acknowledgement_count','duplicate_count','empty_count','uncertain_count'))==len(rows)
    for row in rows:
        if row['summary_count']:
            summaries+=1
            assert row['decision']!='included'
            assert int(row['summary_count'])==sum(c.get("change_message_id")==row["record_id"] for c in cmt)
    if n in expected:
        comp=tuple(int(agg[k]) for k in ['review_comment_count','author_comment_count','acknowledgement_count'])
        assert comp==expected[n],n
        print(n,'matches manual review/author/acknowledgement counts',comp)
assert set(expected).issubset(grouped.keys()) and summaries==55
print('All 50 match the download log and manifest, with all 555 records and 55 linked summaries verified.')
print(Counter(r['decision'] for r in audit))
print('Zero and uncertain:',[r['change_number'] for r in counts if r['review_comment_count']=='0' and r['uncertain_count']!='0'])
PY
tail -n 2 data/download.log; git status --short
````

## 98. Command · completed · exit 0

````text
head -51 data/download.log | tail -50 | cut -d ' ' -f2 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs shasum -a 256
````

## 99. Assistant reply

````text
Implemented [classify_comments.py](./classify_comments.py) and tested it on the same 50 reports we inspected earlier.

## Generated CSV files

| File | Contents |
|---|---|
| [classified_comments.csv](./data/analysis/first_50/classified_comments.csv) | All 555 individual records, including excluded and uncertain ones |
| [report_counts.csv](./data/analysis/first_50/report_counts.csv) | Aggregated counts for all 50 reports, including zero-review reports |

## Classification results

| Metric | Count |
|---|---:|
| Reports processed | 50 |
| Raw messages | 481 |
| Raw comments | 74 |
| **Review comments included** | **30** |
| Excluded records | 514 |
| Flagged for manual verification | 11 |
| Reports with zero included reviews | 39 |

The 30 included review comments consist of 19 inline comments and 11 general comments.

### Excluded records

| Classification | Count |
|---|---:|
| Bot activity | 212 |
| System-generated events | 151 |
| Vote-only messages | 55 |
| Comment summaries | 53 |
| Author comments | 25 |
| CI commands | 11 |
| Acknowledgements | 7 |
| **Total** | **514** |

All 55 comment announcements were verified against their linked comments. Two were classified as bot activity because they also contained automated diagnostics.

## Comparison with our manual review

All six previously inspected examples matched exactly.

| Report | Manual review count | Script count | Author comments | Result |
|---|---:|---:|---:|---|
| 1011510 | 5 | 5 | 6 | ✅ |
| 1011357 | 3 | 3 | 3 | ✅ |
| 1003202 | 2 | 2 | 0 | ✅ |
| 1013022 | 1 | 1 | 1 | ✅ |
| 1012674 | 0 | 0 | 0 | ✅ |
| 1010706 | 0 | 0 | 0 | ✅ |

The author and acknowledgement counts also matched our manual checks.

## Classification audit trail

Each individual record retains fields that let us inspect the decision later.

- `decision` — `included`, `excluded`, or `uncertain`
- `category` — Review, author, bot, vote, summary, etc.
- `reason` — Explanation of the classification
- `raw_text` and `clean_text`
- Author and change owner account IDs
- Comment, message, parent and thread IDs
- File path, line number, patch set and timestamp
- Automation tags and extracted votes

### Uncertain cases

| Reason | Records |
|---|---:|
| Unverified automation status of Archon Spren | 9 |
| Possible duplicate post with different IDs | 1 |
| Ambiguous short response (`yes !`) | 1 |

These are excluded from the primary metric pending verification. Four of the 39 zero-review reports contain uncertain records, so their counts remain provisional.

## Running the script

```bash
source .venv/bin/activate
python classify_comments.py --limit 50
```

The script uses only Python's standard library. I also added [six automated tests](./test_classify_comments.py), all of which passed.

Once downloading finishes, we can process the entire dataset with:

```bash
python classify_comments.py
```

The full-run results will go into a separate `data/analysis/all/` directory.

**The background download is still running.** I verified that all 50 original JSON files remained byte-for-byte unchanged.
````

## 100. Prompt

````text
I think we should test the classifier on a larger sample before moving forward

I noticed things like "Acknowledged" in 1002553 and "Cool, thanks" in 1012970 are being counted as review feedback. Also there's a copied votes notification in 1012127 that shouldn't count

Can you run it on the first 200 reports and look for other cases like these? Check both included and excluded comments so we're not accidentally throwing away actual feedback either

Also look into those uncertain cases from earlier and see if we can verify whether Archon Spren is an automated account

Update the classification rules where necessary and add tests for the issues you find. Show me how the counts change before and after
````

## 101. Assistant update

````text
I’ll run the current classifier on the first 200 reports and save a baseline before changing any rules. I’ll inspect both included and excluded records, check public evidence about Archon Spren, and compare the revised results against the same inputs.
````

## 102. Command · completed · exit 0

````text
pwd; git status --short --branch; tail -n 3 data/download.log; ls -la data/analysis; cat classify_comments.py test_classify_comments.py; .venv/bin/python classify_comments.py --limit 200 --output-dir data/analysis/first_200/before
````

## 103. Web lookup

````text
"Archon Spren" "archonspren" bot OpenDev code review Monty Taylor robot ...
````

## 104. Command · completed · exit 0

````text
curl -sSf --max-time 20 https://review.opendev.org/accounts/38903/detail | tail -n +2 | jq 'del(.email,.avatars)'
curl -fsS --max-time 20 -G 'https://review.opendev.org/changes/' --data-urlencode 'q=projects:inaugust/ message:archon' -d 'n=60' | tail -n +2 | jq -r '.[]|[._number,.project,.subject]|@tsv'
curl -fsS --max-time 20 -G 'https://review.opendev.org/changes/' --data-urlencode 'q=message:archonspren' -d 'n=15' | tail -n +2 | jq -r '.[]|[._number,.project,.subject]|@tsv'
````

## 105. Command · completed · exit 0

````text
curl -sSf --max-time 20 https://review.opendev.org/changes/1011096/revisions/current/commit | tail -n +2 | jq -r .message
curl -sSf --max-time 20 https://review.opendev.org/changes/1011682/revisions/current/commit | tail -n +2 | jq -r .message
jq -c '[.detail.messages[]|.author|select(._account_id==38903)|del(.email)]|unique' data/1013426.json
````

## 106. Web lookup

````text
https://review.opendev.org/accounts/38903/detail
````

## 107. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
print(len(a),C(r['category'] for r in a))
print('Uncertain:')
for r in a:
 if r['decision']=='uncertain': print(r['change_number'],r['author_name'],r['reason'],repr(r['clean_text'][:110]))
print("Included:")
show([r for r in a if r['decision']=='included'],110)
print('agent display name')
people={}
for r in reports:
 raw=json.load(open('data/'+r['change_number']+'.json'))
 for x in raw['detail']['messages']+sum(raw['comments'].values(),[]):
  u=x.get('author',{})
  if re.search(r'bot|agent|\bci\b|deploy|robot|automation|zuul|jenkins',str(u.get('display_name',''))+' '+u.get('name','')+' '+u.get('username',''),re.I) or u.get('tags'):people[u.get('_account_id')]=(u.get('name'),u.get('display_name'),u.get('tags'))
print(people)
PY
````

## 108. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
for cat in ['system','bot','vote','summary','acknowledgement','operational','author']:
 rows=[r for r in a if r['category']==cat]
 print(cat,len(rows))
 if cat=='system':
  print(C(r['tag'] for r in rows))
  for r in rows:
   if r["author_id"]!=r["owner_id"] and r['tag']!='autogenerated:gerrit:merged' and ('\n\n' in r['clean_text'] or r['tag'].endswith('abandon')):print(r['change_number'],r['tag'],r['clean_text'][:145].replace('\n',' '))
 elif cat=='bot':print(C((r['author_name'],r['tag']) for r in rows))
 elif cat=='vote':print(C(r['votes'] for r in rows))
 elif cat=='summary':print(C(re.sub(r'\d+','N',r['raw_text'].replace(r['votes'],'')).strip() for r in rows).most_common(12))
 elif cat=='author':show(rows[20:],64)
 elif cat=='operational':print(C(r['clean_text'][:80] for r in rows))
 else:show(rows,80)
print('uncertain details')
for r in a:
 if (r['category']=='uncertain' and r['author_id']!='38903') or (r['change_number'] in ('1012664','1012127','1013396','1010712') and r['decision']=='included' and r['source']=='message'):print(r['change_number'],r['owner_id'],r['author_id'],r['tag'],r['file_path'],repr(r['raw_text'][:800]))
PY
````

## 109. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
for r in a:
 t=r['raw_text']
 if (r['category']=='system' and not r['tag']) or ('copied votes on' in t.lower()) or r['change_number'] in ('1010712','984120','1013396','1012970','1012127','1002553','1012988','1013552','1012744','1013502','1012580','1011833') and r['category'] in ('review','uncertain','acknowledgement') and (len(t)<100 or r['change_number']=='1010712'):
  print(r['change_number'],r['category'],r['author_name'],r['votes'],r['file_path'][:20],r['line'],r['in_reply_to'][:6],repr(t[:170]))
print('possible system feedback')
for r in a:
 if r['category']=='system' and r['tag'] and not re.match(r'^(Uploaded patch set |Published edit |Change has been successfully merged|Patch Set \d+: (Patch Set \d+ was rebased|Commit message was updated)|Abandoned|Hashtag|Set |Topic|Reverted|This change has been reverted|Restored)',r['raw_text']):
  print(r['change_number'],r['tag'],r['raw_text'][:150])
print("bots")
print(C((r['author_id'], (r['clean_text'] or r['raw_text']).splitlines()[0][:53]) for r in a if r['category']=='bot').most_common(40))
PY
````

## 110. Command · completed · exit 0

````text
curl -sSf --max-time 15 https://review.opendev.org/accounts/34853/detail | tail -n +2 | jq 'del(.email,.avatars)'
jq -r '.detail as $d | "\n\($d._number) \($d.subject)", ($d.messages[]|select(.tag==null or .tag=="autogenerated:gerrit:abandon") | [.id[:7],.author.name,.message[:180]]|@tsv),(.comments[][] | [.change_message_id[:7],.author.name,.in_reply_to,.message[:185]] | @tsv)' data/{1010712,1013396,1013502,1012955,1012928,1013045,1011833}.json | head -85
````

## 111. Assistant update

````text
The baseline has 159 included comments and 15 uncertain records. I verified that OpenDev lists Archon Spren as “Archon [review agent]”, and the project describes how Archon posts reviews and votes. I also found substantive feedback starting with “Acknowledged”, “Cool”, and “LGTM”, so the new rules need to check the whole post.
````

## 112. Web lookup

````text
"netapp-ontap-ci" third party CI OpenStack netapp manila "NetApp-CI"
````

## 113. Command · completed · exit 0

````text
curl -LfSs --max-time 15 'https://wiki.openstack.org/wiki/ThirdPartySystems/NetApp_CI' | grep -iE '(netapp-ontap|NetApp-CI|Gerrit|<title|contact info|recheck|ontap)' | cut -c1-200 | head -20
jq -r '.detail.messages[]|select(.author._account_id==38903)|{user:.author.username,name:.author.display_name}' data/1013426.json | head -4
jq -r '.detail as $d| .comments[][] | select(.message|test("yes !|Acknowledged$|What Sean said|thanks for the quick turnaorund|\uD83D\uDC46|Much cleaner")) | [ $d._number, .message[:70], .id, .change_message_id[:7],.in_reply_to,.unresolved,.line,.range] | @json' data/{1002553,1012970,1010712,1012988,1012127,1008029,1013396}.json
````

## 114. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
for r in a:
 if r['change_number']=='1012664' and r['author_id']=='34567' or r['change_number']=='1012127' and 'copied votes' in r['raw_text'].lower():
  print(r['author_name'],r['tag'],r['record_id'][:6],r['change_message_id'][:6],repr(r['raw_text'][:440]))
 if r['category']=='operational' and len(r['clean_text'])>85: print(r['change_number'],r['author_id']==r['owner_id'],repr(r['clean_text'][:350]))
print('Other categories with recheck:');show([r for r in a if 'recheck' in r['clean_text'].lower() and r['category'] in ['review','author']])
for r in a:
 if r['category']=='system' and r['tag'].endswith('abandon'): print(r['change_number'],r['author_id']==r['owner_id'],r['raw_text'][:130].replace('\n',' '))
PY
````

## 115. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
for r in a:
 if r['tag'].endswith(('newPatchSet','newWipPatchSet')) and r['category']=='system':
  lines=[line for line in r['raw_text'].strip().splitlines()[1:] if line and not line.startswith(('Outdated Votes:', 'Copied Votes:', '* ', 'The following files contain Git conflicts:'))]
  if lines: print(r['change_number'],str(lines)[:200])
for r in a:
 if r['category']=='review' and r['scope']=='general' and (r['clean_text'].strip()[:8].lower() in ['looks li','lgtm, st'] or len(r['clean_text'])<88):
  print(r['change_number'], r['in_reply_to'][:5], repr(r['clean_text']))
print('per report');print([(r['change_number'],r['review_comment_count']) for r in reports if int(r['review_comment_count'])])
PY
````

## 116. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))

import hashlib
for r in reports:
 file = pathlib.Path(f"data/{r['change_number']}.json")
 print(file,hashlib.sha256(file.read_bytes()).hexdigest())
PY
````

## 117. Command · completed · exit 0

````text
jq -r '.detail.messages[]| select(.author._account_id==38903)|[.author.display_name,.id[:6],.message[:55]]|@tsv' data/1013406.json
jq -r '.comments["/PATCHSET_LEVEL"][]? |select(.message|test("drops?|dropping to|approving|to a \\+|\\+1 for now|Merging based"))|[.author.name,.message]|@tsv' data/{1012127,1012744,1012580,1013552,1013163}.json 
curl -fsS --max-time 15 'https://review.opendev.org/accounts/38816/detail' | tail -n +2 | jq 'del(.email,.avatars)'
````

## 118. Assistant update

````text
I found more false positives in vote coordination notes and a correction about which AI tool drafted a review. On the excluded side, I found two `recheck` posts with useful explanations from the change owners. I’ll keep that text as author discussion and test the same pattern with reviewer feedback.
````

## 119. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 120. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 121. Command · completed · exit 0

````text
.venv/bin/python classify_comments.py --limit 200; git diff --stat; tail -n 2 data/download.log
````

## 122. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
b=load(base=p)
newreports=load('report_counts',p)
for r,s in zip(a,b):
 if r['category']!=s['category']:
  print(s['change_number'],r['category'],'->',s['category'],repr((r['clean_text'] or r['raw_text'])[:93]))
print(C((r['category'],s['category']) for r,s in zip(a,b) if r['category']!=s['category']))
print('details',[(r['change_number'],r['review_comment_count'],s['review_comment_count']) for r,s in zip(reports,newreports) if r['review_comment_count']!=s['review_comment_count']])
for k in newreports[0]:
 if k.endswith('_count'): print(k,sum(int(x.get(k,0)) for x in reports),sum(int(x[k]) for x in newreports))

PY
````

## 123. Command · completed · exit 0

````text
git diff -- classify_comments.py
````

## 124. Command · failed · exit 1

````text
.venv/bin/python -m unittest test_classify_comments
````

## 125. Assistant update

````text
The revised count is 137, down from 159. I checked each of the 22 removals. They were acknowledgements, vote or merge coordination, the copied-vote notice, and one attribution correction. I’ll add tests for those patterns and for similar-looking posts that contain technical feedback.
````

## 126. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 127. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 128. File edit · completed

````text
update $PROJECT/test_classify_comments.py
````

## 129. Command · completed · exit 0

````text
.venv/bin/python -m unittest -v test_classify_comments; .venv/bin/python classify_comments.py --limit 200; git diff --check; tail -1 data/download.log; git status --short
````

## 130. Assistant update

````text
All 14 tests pass, including eight new tests. I’ll now check that both runs contain the same 2,602 source records and write a comparison CSV with the previous and revised decisions for each changed record.
````

## 131. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))
b=load(base=p)
new=load('report_counts',p)
key=lambda r:(r['change_number'],r['source'],r['record_id'])
assert len(set(map(key,b)))==len(b)==len(a)
assert [(key(r),r['raw_text']) for r in a]==[(key(r),r['raw_text']) for r in b]
manifest=load("closed_changes_2026_11",pathlib.Path('data'))[:200]
assert [r['change_number'] for r in new]==[r['change_number'] for r in reports]==[r['change_number'] for r in manifest]
assert len(new)==len(set(r['change_number'] for r in new))==200
parts="review_comment_count bot_comment_count author_comment_count acknowledgement_count system_event_count vote_only_count summary_count operational_count metadata_count duplicate_count empty_count uncertain_count".split()
ids=collections.defaultdict(list)
for r in b:
 assert r['reason'] and r['raw_text']
 ids[r['change_number']].append(r)
for report in new:
 n=report['change_number']
 rows=ids[n]
 d=json.load(open(f"data/{n}.json"))
 assert C((src,item['id'],item['message']) for src,group in [('message',d['detail']['messages']),('comment',sum(d['comments'].values(),[]))] for item in group)==C((r['source'],r['record_id'],r['raw_text']) for r in rows)
 assert sum(int(report[k]) for k in parts)==len(rows)==int(report['raw_message_count'])+int(report['raw_comment_count'])
 included=[r for r in rows if r['decision']=='included']
 assert len(included)==int(report['review_comment_count'])==int(report['general_comment_count'])+int(report['inline_comment_count'])
 assert len({r['thread_root_id'] for r in included})==int(report['review_thread_count'])
 assert all(r['author_id']!=r['owner_id'] and r['author_id'] not in ('38903','34853') and r['clean_text'] and not r['tag'].startswith('autogenerated:') for r in included)
 assert all(not r['summary_count'] or r['clean_text'] for r in included)
 assert all(r['summary_count']==r['linked_comment_count'] for r in rows if r['summary_count'])
expected={'1011510':(5,6,1),'1011357':(3,3,0),'1003202':(2,0,0),'1013022':(1,1,0),'1012674':(0,0,0),'1010706':(0,0,0)}
actual={row['change_number']:tuple(int(row[k]) for k in ('review_comment_count','author_comment_count','acknowledgement_count')) for row in new if row['change_number'] in expected}
assert expected==actual
changes=[]
for old,r in zip(a,b):
 if (old['decision'],old['category'])==(r['decision'],r['category']):continue
 changes.append(dict(change_number=r['change_number'],project=r['project'],source=r['source'],author_name=r['author_name'],before_decision=old['decision'],after_decision=r['decision'],before_category=old['category'],after_category=r['category'],review_count_change=int(r['decision']=='included')-int(old['decision']=='included'),before_reason=old['reason'],after_reason=r['reason'],record_id=r['record_id'],raw_text=r['raw_text']))
with (p/'classification_changes.csv').open('w',encoding='utf-8',newline='') as file:
 w=csv.DictWriter(file,fieldnames=changes[0])
 w.writeheader()
 w.writerows(changes)
assert load('classification_changes',p)==[{k:str(v) for k,v in r.items()} for r in changes]
print('Verified all reports, source texts, category counts, links and original six examples.')
print('Changes %d on %d reports'% (len(changes),len(set(r['change_number'] for r in changes))))
print(C((r['before_category'],r['after_category']) for r in changes))
print('disclosed',C((r['category'],r['change_number']) for r in b if r['ai_assistance_disclosed']=='True'))
print('Uncertain now',[(r['change_number'],r['reason']) for r in b if r['category']=='uncertain'])
print('Before and after',C(r['decision'] for r in a),C(r['decision'] for r in b))
print('Summary announcements:',sum(bool(r['summary_count']) for r in b))
for k in new[0]:
 if k.endswith('_count'): print(k,sum(int(x.get(k,0)) for x in reports),sum(int(x[k]) for x in new))
print('reports changed',sum(x['review_comment_count']!=y['review_comment_count'] for x,y in zip(reports,new)))
PY
````

## 132. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,re,json,collections,pathlib
C=collections.Counter
p=pathlib.Path('data/analysis/first_200')
def load(name="classified_comments",base=p/'before'):
 with (base/(name+'.csv')).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))
a=load()
reports=load('report_counts')
def show(rows,n=120):
 for r in rows:
  print(r['change_number'],r['source'][0]+r['scope'][0],r['author_id'],r['category'][:3],(r['clean_text'] or r['raw_text'])[:n].replace('\n',' '))

import hashlib
for r in reports:
 file = pathlib.Path(f"data/{r['change_number']}.json")
 print(file,hashlib.sha256(file.read_bytes()).hexdigest())
PY
````

## 133. Command · completed · exit 0

````text
git diff --check; git status --short; ls -lh data/analysis/first_200/ data/analysis/first_200/before; tail -n 2 data/download.log; grep -E '^(1002553|1012970|1012127),' data/analysis/first_200/report_counts.csv
````

## 134. Assistant reply

````text
I tested the classifier on the first **200 reports**, covering 2,602 individual records. All three issues you identified were confirmed and corrected.

The revised classifier counts **137 review comments**, down from 159, a reduction of 13.8%.

## 1. Before and after

| Metric | Before | After | Change |
|---|---:|---:|---:|
| **Review comments** | **159** | **137** | **−22** |
| Inline comments | 104 | 96 | −8 |
| General comments | 55 | 41 | −14 |
| Reviewer replies | 21 | 13 | −8 |
| Review threads | 138 | 124 | −14 |
| Author comments | 110 | 107 | −3 |
| Acknowledgements | 13 | 24 | +11 |
| Bot activity | 1,020 | 1,031 | +11 |
| System events | 642 | 646 | +4 |
| Operational messages | 71 | 83 | +12 |
| Uncertain records | 15 | 1 | −14 |
| Reports with zero review comments | 144 | 148 | +4 |

Overall, 41 records changed classification across 24 reports.

## 2. Issues corrected

### Your three examples

| Report | Previous count | Revised count | Explanation |
|---|---:|---:|---|
| [1002553](./data/1002553.json) | 11 | 6 | Four `Acknowledged` replies and one `Yep, makes sense` |
| [1012970](./data/1012970.json) | 2 | 1 | `Cool, thanks` |
| [1012127](./data/1012127.json) | 5 | 2 | Copied-vote notification, acknowledgement and vote coordination |

### Additional false positives

I found several other recurring patterns.

| Report | Actual text | New classification |
|---|---|---|
| 1012744 | `Acknowledged` | Acknowledgement |
| 1012988 | `What Sean said` | Acknowledgement |
| 1012125 | `dropping to a +1 so we can merge everything at once. lgtm though` | Vote coordination |
| 1013552 | `single-approving gate fix` | Operational |
| 1012581 | `Code looks ok. Merging based on 3 +1 from PTP team.` | Vote coordination |
| 719363 | `Published edit on patch set 1.` | System event |
| 1010187 | `check experimental` | CI command |

The 22 previously included records that were removed break down into:

- 10 acknowledgements
- 10 voting or merge coordination messages
- 1 copied-vote notification
- 1 review attribution correction

## 3. Checking for incorrectly excluded feedback

I checked the excluded categories too, including acknowledgements, votes, bot responses, author comments, CI commands and system events.

I found several cases where overly aggressive filtering could remove legitimate feedback. The updated rules preserve these examples.

**[1012969](./data/1012969.json)**

> Acknowledged the intention towards a more robust start-up phase - better than what was in the vault app.

**[1012969](./data/1012969.json)**

> Cool. Instead of trying to read, probably add to the baomon config options so it can be overridden …

**[1009987](./data/1009987.json)**

> LGTM. It renders a static [oslo_messaging_rabbit] heartbeat_in_pthread = True file …

All three remain included because they contain additional technical feedback.

I also preserved short inline suggestions such as `mock_enabled`, `nit, typo`, and single-word corrections. A minimum word-count filter would incorrectly discard these.

Two previously uncertain `recheck` messages contained additional explanations written by change owners. They're now classified as author discussion, with the CI command separated from the remaining text.

I found no previously excluded records in this sample that clearly warranted promotion to the primary review count.

## 4. Archon Spren is a verified review agent

I checked [Archon's public Gerrit account](https://review.opendev.org/accounts/38903/detail). It explicitly identifies itself as a review agent.

```json
{
  "_account_id": 38903,
  "name": "Archon Spren",
  "display_name": "Archon [review agent]",
  "username": "archonspren"
}
```

The project's [review-routing implementation](https://review.opendev.org/c/inaugust/nale/+/1011682) also describes how Archon receives review requests and submits votes through an automated workflow.

I've added its account ID to the known automation list.

| Account | ID | Classification |
|---|---:|---|
| Archon Spren | 38903 | Automated review agent |
| Sword Nimi | 38816 | Coding agent |
| NetApp-CI | 34853 | Third-party CI |

The [Sword Nimi account](https://review.opendev.org/accounts/38816/detail) explicitly identifies itself as a coding agent. NetApp's automated testing role is also documented in [OpenDev's Manila project discussions](https://meetings.opendev.org/irclogs/%23openstack-manila/%23openstack-manila.2026-03-27.log.html).

### An interesting distinction

[Report #1012664](./data/1012664.json) contains a reviewer who explicitly disclosed using an AI assistant to draft feedback.

I've added an `ai_assistance_disclosed` field to track this separately. The six substantive comments remain included because they were submitted through a human reviewer's account. The standalone correction about which AI tool was used is excluded.

This is a methodological decision worth keeping visible if we're studying human review behaviour.

## 5. Remaining uncertainty

Only one record remains uncertain.

In [report #1013045](./data/1013045.json), the author submitted two identical replies to the same parent comment, 33 seconds apart, with different comment IDs.

The first is counted as an author comment. The second remains flagged as a possible duplicate because we cannot establish whether the repetition was intentional.

## 6. Generated files

| File | Contents |
|---|---|
| [Updated classified comments](./data/analysis/first_200/classified_comments.csv) | All 2,602 records |
| [Updated report counts](./data/analysis/first_200/report_counts.csv) | All 200 reports |
| [Classification changes](./data/analysis/first_200/classification_changes.csv) | All 41 changed decisions, with previous and revised reasons |
| [Previous classified comments](./data/analysis/first_200/before/classified_comments.csv) | Original baseline |
| [Previous report counts](./data/analysis/first_200/before/report_counts.csv) | Original aggregate counts |

I'd particularly recommend inspecting the **classification changes CSV**. It makes reviewing the rule changes much easier.

## 7. Tests and verification

Updated [classify_comments.py](./classify_comments.py) and [test_classify_comments.py](./test_classify_comments.py).

- All 14 automated tests passed, including eight new tests.
- All six originally hand-reviewed examples still match.
- All 262 comment announcements matched their linked comment counts.
- All 200 reports are present in both runs.
- All 200 raw JSON files remain byte-for-byte unchanged.

The downloader is still running uninterrupted.

**My recommendation:** Keep the revised rules for now. Before treating the final counts as research-ready, we should validate them against a randomly selected sample from the complete month. The first 200 reports are chronologically clustered, which can overrepresent particular projects and recurring review patterns.
````

## 135. Prompt

````text
Okay lets stick with these classification rules for now. We can validate them again on a random sample once the entire dataset is downloaded

Lets move on to the visualization part

I want to see the distribution of review comments per report. Use matplotlib and seaborn and generate a histogram and a box plot. Since quite a few reports have zero comments maybe also have a separate chart showing the distribution among reports that actually received feedback

Also calculate some basic descriptive statistics like mean, median, standard deviation, quartiles and the percentage of reports with zero comments

Use the first 200 reports for now but keep the script reusable so we can run it on the entire dataset later without changing the code. Save the figures as high resolution pngs and make sure the sample results are clearly labelled
````

## 136. Assistant update

````text
I’ll use the existing 200-report CSV and leave the classification rules unchanged. I’ll check the distribution first, then use Matplotlib and Seaborn to create the figures and a reusable statistics export.
````

## 137. Command · completed · exit 0

````text
pwd; git status --short --branch; ls -la; cat requirements.txt; ls -lh data/analysis/first_200; head -n 3 data/analysis/first_200/report_counts.csv; tail -n 2 data/download.log; .venv/bin/python -V; .venv/bin/python -m pip list; .venv/bin/python - <<'PY'
from collections import Counter
import csv, statistics as s
with open("data/analysis/first_200/report_counts.csv", newline="", encoding="utf-8") as f:
 rows=list(csv.DictReader(f))
print(len(rows),len({r['change_number'] for r in rows}), min(r['closed_utc'] for r in rows),max(r['closed_utc'] for r in rows))
print(Counter(r['status'] for r in rows))
all_counts=[int(r['review_comment_count']) for r in rows]
for a in [all_counts,list(filter(bool,all_counts))]:
 print('n',len(a),'total',sum(a), 'frequencies', sorted(Counter(a).items()))
 print('mean',s.mean(a),'median',s.median(a),'sd',s.stdev(a),'quartiles',s.quantiles(a,method='inclusive'))
PY
````

## 138. Command · completed · exit 0

````text
.venv/bin/python -m pip install --disable-pip-version-check --only-binary=:all: matplotlib seaborn pandas numpy && .venv/bin/python -m pip check
````

## 139. Assistant update

````text
The sample has 148 reports with zero review comments and 52 with feedback. I’ll give the feedback-only histogram its own scale and show both groups side by side in the box plot. I’ll use sample standard deviation and label the figures as the first 200 reports by closure time.
````

## 140. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd, seaborn as sns
print(mpl.__version__,np.__version__,pd.__version__,sns.__version__)
counts=pd.read_csv('data/analysis/first_200/report_counts.csv')['review_comment_count']
print(counts.describe())
fig,ax = plt.subplots()
sns.histplot(x=counts,discrete=True, shrink=.8,ax=ax)
print([int(p.get_height()) for p in ax.patches])
print('max',counts.max())
PY
````

## 141. Command · completed · exit 0

````text
ps -Ao pid,etime,stat,%cpu,args | grep -E '[P]ython -|[f]c-list|[Pp]ython .*download_changes' | head ; ls -l ~/.matplotlib/ 2>/dev/null; ls -l ~/.cache/matplotlib 2>/dev/null; tail -2 data/download.log
````

## 142. File edit · completed

````text
add $PROJECT/visualize_comments.py
update $PROJECT/requirements.txt
````

## 143. Command · completed · exit 0

````text
.venv/bin/python visualize_comments.py && cat data/analysis/first_200/figures/descriptive_statistics.csv && ls -lh data/analysis/first_200/figures; git status --short; tail -1 data/download.log
````

## 144. Command · completed · exit 0

````text
tmpdir=$(mktemp -d); echo "$tmpdir"; sips --resampleWidth 1080 data/analysis/first_200/figures/*.png --out "$tmpdir" >/dev/null
````

## 145. Image inspected

````text
file://$TMPDIR/tmp.f2uOM4WHYE/review_histogram.png
````

## 146. Image inspected

````text
file://$TMPDIR/tmp.f2uOM4WHYE/feedback_histogram.png
````

## 147. Image inspected

````text
file://$TMPDIR/tmp.f2uOM4WHYE/review_boxplot.png
````

## 148. Command · completed · exit 0

````text
preview_dir='$TMPDIR/tmp.f2uOM4WHYE'
ls -lh "$preview_dir" && rm "$preview_dir/review_histogram.png" "$preview_dir/feedback_histogram.png" "$preview_dir/review_boxplot.png" && rmdir "$preview_dir"
````

## 149. Assistant update

````text
The three charts are rendered. The feedback-only histogram shows that 23 of 52 reports received exactly one comment, and the median was two. I’ll verify the image resolution and statistics, then test the script with a larger input and with no positive counts.
````

## 150. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import contextlib, io, math
import tempfile
import pandas as pd, numpy as np
from PIL import Image
from visualize_comments import *
from matplotlib.text import Text
from statistics import stdev, quantiles, mean, median
from collections import Counter

base=DEFAULT_CSV.parent / "figures"
raw=read_reports(DEFAULT_CSV)
counts=raw[METRIC]
assert len(counts)==200 and counts.sum()==137
dist=pd.read_csv(base/'descriptive_statistics.csv')
for i, vals in enumerate([counts,counts[counts>0]]):
 r=dist.iloc[i]
 v=vals.tolist()
 assert r.reports==len(v) and r.total_review_comments==sum(v)
 assert all(math.isclose(x,y,rel_tol=1.e-8) for x,y in [(r['mean'],mean(v)),(r.sample_std_dev,stdev(v)),(r['median'],median(v)),(r.zero_percent,100*v.count(0)/len(v))])
 assert [r.q1,r['median'],r.q3]==quantiles(v,n=4,method='inclusive')
 assert r['max']==max(v) and r['min']==min(v)
 chart=histogram(vals,'test','',positive=bool(i))
 bins={round(b.get_x()+b.get_width()/2):int(b.get_height()) for b in chart.axes[0].patches if b.get_height()}
 assert bins==dict(Counter(v))
 plt.close(chart)
 print(r.group, len(v),'stats and bins OK',bins)
for path in base.glob("*.png"):
 with Image.open(path) as img:
  print(path, img.size,img.info['dpi'])
  assert img.size==(3600,2100) and round(img.info["dpi"][0])==300
  img.verify()
with tempfile.TemporaryDirectory() as tmp:
 folder=Path(tmp)/'all'
 folder.mkdir()
 for vals in [[0]*5,[1],[2,3,4,6,8,9], [0]*3000+[1]*701+[3]*350+[5]*50+[19]*100+[134]]:
  path=folder/'report_counts.csv'
  pd.DataFrame({'change_number':range(len(vals)),METRIC:vals}).to_csv(path,index=False)
  with contextlib.redirect_stdout(io.StringIO()):
   generate(path,folder/'figures')
  out=pd.read_csv(folder/'figures'/'descriptive_statistics.csv')
  assert len(out)==2 and out.iloc[0]['reports']==len(vals) and out.iloc[1]['reports']==sum(x>0 for x in vals)
  print(f'Passed simulated {len(vals)} rows, range {min(vals)}–{max(vals)}.')
  assert out.iloc[0]['dataset'].startswith('Full dataset')
  assert len(list((folder/'figures').glob('*.png')))==3
  s=pd.Series(vals)
  box=box_plot(s,s[s>0],dataset_label(path,len(vals)),'')
  box.canvas.draw()
  rend=box.canvas.get_renderer()
  print('Box plot label left bounds:', [t.get_window_extent(rend).x0.item() for t in box.axes[0].get_yticklabels()])
  plt.close(box)
print('All checked.')
PY
````

## 151. File edit · completed

````text
update $PROJECT/visualize_comments.py
````

## 152. Command · completed · exit 0

````text
.venv/bin/python visualize_comments.py && .venv/bin/python - <<'PY'
from pathlib import Path
import contextlib, io, math
import tempfile
import pandas as pd, numpy as np
from PIL import Image
from visualize_comments import *
from matplotlib.text import Text
from statistics import stdev, quantiles, mean, median
from collections import Counter

base=DEFAULT_CSV.parent / "figures"
raw=read_reports(DEFAULT_CSV)
counts=raw[METRIC]
assert len(counts)==200 and counts.sum()==137
dist=pd.read_csv(base/'descriptive_statistics.csv')
for i, vals in enumerate([counts,counts[counts>0]]):
 r=dist.iloc[i]
 v=vals.tolist()
 assert r.reports==len(v) and r.total_review_comments==sum(v)
 assert all(math.isclose(x,y,rel_tol=1.e-8) for x,y in [(r['mean'],mean(v)),(r.sample_std_dev,stdev(v)),(r['median'],median(v)),(r.zero_percent,100*v.count(0)/len(v))])
 assert [r.q1,r['median'],r.q3]==quantiles(v,n=4,method='inclusive')
 assert r['max']==max(v) and r['min']==min(v)
 chart=histogram(vals,'test','',positive=bool(i))
 bins={round(b.get_x()+b.get_width()/2):int(b.get_height()) for b in chart.axes[0].patches if b.get_height()}
 assert bins==dict(Counter(v))
 plt.close(chart)
 print(r.group, len(v),'stats and bins OK',bins)
for path in base.glob("*.png"):
 with Image.open(path) as img:
  print(path, img.size,img.info['dpi'])
  assert img.size==(3600,2100) and round(img.info["dpi"][0])==300
  img.verify()
with tempfile.TemporaryDirectory() as tmp:
 folder=Path(tmp)/'all'
 folder.mkdir()
 for vals in [[0]*5,[1],[2,3,4,6,8,9], [0]*3000+[1]*701+[3]*350+[5]*50+[19]*100+[134]]:
  path=folder/'report_counts.csv'
  pd.DataFrame({'change_number':range(len(vals)),METRIC:vals}).to_csv(path,index=False)
  with contextlib.redirect_stdout(io.StringIO()):
   generate(path,folder/'figures')
  out=pd.read_csv(folder/'figures'/'descriptive_statistics.csv')
  assert len(out)==2 and out.iloc[0]['reports']==len(vals) and out.iloc[1]['reports']==sum(x>0 for x in vals)
  print(f'Passed simulated {len(vals)} rows, range {min(vals)}–{max(vals)}.')
  assert out.iloc[0]['dataset'].startswith('Full dataset')
  assert len(list((folder/'figures').glob('*.png')))==3
  s=pd.Series(vals)
  box=box_plot(s,s[s>0],dataset_label(path,len(vals)),'')
  box.canvas.draw()
  rend=box.canvas.get_renderer()
  print('Box plot label left bounds:', [t.get_window_extent(rend).x0.item() for t in box.axes[0].get_yticklabels()])
  plt.close(box)
print('All checked.')
PY
.venv/bin/python -m pip check; .venv/bin/python -m unittest -q; git diff --check; git status --short; tail -1 data/download.log
````

## 153. Assistant reply

````text
Generated all three figures using Matplotlib and Seaborn, based on the revised classification results for the first 200 reports.

**74% of the sampled reports received zero review comments.** Among the 52 reports that received feedback, the median was two comments.

## 1. Distribution of review comments

### All 200 reports

![Review comments histogram](./data/analysis/first_200/figures/review_histogram.png)

### Reports with at least one review comment

![Feedback-only histogram](./data/analysis/first_200/figures/feedback_histogram.png)

### Box plot comparison

![Review comments box plot](./data/analysis/first_200/figures/review_boxplot.png)

All figures are saved at **3600 × 2100 pixels, 300 DPI**, with explicit sample labels.

## 2. Descriptive statistics

| Statistic | All reports | Reports with feedback |
|---|---:|---:|
| Reports | 200 | 52 |
| Total review comments | 137 | 137 |
| Mean | 0.685 | 2.635 |
| Median | 0 | 2 |
| Standard deviation | 1.664 | 2.360 |
| Minimum | 0 | 1 |
| First quartile (Q1) | 0 | 1 |
| Third quartile (Q3) | 1 | 3 |
| Maximum | 14 | 14 |
| Zero comments | 148 | 0 |
| Zero-comment percentage | 74% | 0% |

[Download descriptive statistics CSV](./data/analysis/first_200/figures/descriptive_statistics.csv)

I used sample standard deviation (`ddof=1`) and linear interpolation for quartiles.

## 3. Initial observations

- Only **26%** of reports received qualifying review feedback.
- Of those receiving feedback, **44.2%** received exactly one comment.
- The distribution is strongly right-skewed, with a maximum of 14 comments.
- The median is considerably lower than the mean, reflecting the concentration of reports with little or no feedback.

These are preliminary findings. The first 200 reports cover November 1–3 chronologically and may not represent the entire month.

## 4. Reusable implementation

Created [visualize_comments.py](./visualize_comments.py) and updated [requirements.txt](./requirements.txt).

To regenerate the current sample:

```bash
python visualize_comments.py
```

To generate the same figures and statistics for the complete dataset once classification finishes:

```bash
python visualize_comments.py \
  --csv data/analysis/all/report_counts.csv
```

The script automatically adjusts the labels, report counts, axis ranges and output directory.

I also verified the statistics independently and tested the plotting script with a simulated 4,202-report dataset.

The classification rules remain unchanged, and the background download is still running.
````

## 154. Prompt

````text
Interesting that 74% of the reports have no review comments at all. Obviously we can't generalize from this sample yet

Lets start thinking about the hypotheses now. I'm thinking larger code changes might receive more comments, also changes that go through multiple revisions might have more discussion

What other factors could explain why some reports receive significantly more comments than others?

Go through the data we're already collecting and suggest 4 or 5 meaningful hypotheses that we can actually test. For each one explain the reasoning, what variables we'd need and how we could evaluate it statistically and through individual case studies

Also point out any potential biases or limitations with each hypothesis. I don't want to confuse correlation with causation

Lets discuss these first before writing any more code
````

## 155. Assistant update

````text
I’ll check the fields in the downloaded reports and match them to the first 200 counts. Then I’ll suggest five testable hypotheses with case-study examples and flag where the timing makes causal claims especially risky. I’ll keep this read-only.
````

## 156. Command · completed · exit 0

````text
pwd; head -n 2 data/analysis/first_200/report_counts.csv; tail -n 1 data/download.log; jq '.detail | keys' data/1012127.json; jq '.detail|{_number,project,status,branch,created,updated,current_revision_number,insertions,deletions,submitted,subject,owner:.owner._account_id,reviewers:(.reviewers|keys),total_comment_count,hashtags,topic,has_review_started,work_in_progress,is_private,labels:(.labels|keys)}' data/{1012127,1002553,1011510,1010706}.json; head -3 data/analysis/first_200/figures/descriptive_statistics.csv; git status --short
````

## 157. Command · completed · exit 0

````text
jq -r '.detail as $d | "\n\($d._number) \($d.project) \($d.branch) \($d.created) \($d.subject)",($d.reviewer_updates[]|[.updated,.updated_by._account_id,.reviewer._account_id,.reviewer.name,(.reviewer.tags//[]|join(",")),.state]|@tsv)' data/{1011510,1012988,1012127,1002553,1010706}.json
jq -r '.detail|[._number,.project,.branch,.change_id,.current_revision_number,.insertions,.deletions,.subject]|@tsv' data/{1004576,985874,1012254,1012255,1012256,1012927,1012928,1012883}.json
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail|.branch' | sort | uniq -c | sort -nr | head -20
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail|([.messages[]|select(.tag=="autogenerated:zuul:check" and ._revision_number==1)]|first|.message//"no PS1 check")|split("\n")[0]'|sort|uniq -c |sort -nr |head
````

## 158. Command · completed · exit 0

````text
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail as $d | [ $d.reviewer_updates[] | select(.state=="REVIEWER" and .updated_by._account_id==$d.owner._account_id and .reviewer._account_id!=$d.owner._account_id and .reviewer.tags==null) ] as $added | select(($added|length)>0)|[$d._number,$d.project,$d.created, $added[0].updated, ($added|length),$d.subject[:35]]|@tsv' | head -35
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail | [._number, .project,.branch, .current_revision_number,(.insertions+.deletions), ([.messages[]|select(.tag=="autogenerated:zuul:check" and ._revision_number==1)]|first|.message//"no PS1 check"|split("\n")[0]),.subject[:50]]|@tsv' | grep -E 'openstack/nova|openstack/blazar|masakari-dashboard|starlingx/stx-puppet|x/group-based-policy|starlingx/config|openstack/mistral|openstack/ironic|starlingx/utilities'
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail|[._number,.project, .current_revision_number,(.insertions+.deletions),.subject[:60]]|@tsv' |sort -k4 -nr |head -14
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail|.current_revision_number'|sort -n |uniq -c
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -r '.detail |.project'| sort|uniq -c|sort -nr|head -14
````

## 159. Command · completed · exit 0

````text
jq -r '.detail as $d | [$d._number,$d.project,$d.branch, $d.owner._account_id,$d.status,$d.change_id[:9], ($d.insertions+$d.deletions),$d.current_revision_number,$d.created[:16],$d.submitted[:16],([$d.messages[]|select(.tag=="autogenerated:zuul:check" and ._revision_number==1)] | first | [.date[:16],.message[:24]]|join(" ")), ([$d.reviewer_updates[]|select(.state=="REVIEWER" and .updated_by._account_id==$d.owner._account_id and .reviewer._account_id!=$d.owner._account_id)|[.updated[:16],.reviewer._account_id]|join("=")] |join(" ")), $d.messages[0].message[:60]]|@tsv' data/{1012969,1012970,1012924,1012929,1013574,1013588,1013364,1012863,1012533,1012955,1012736,1012988,1011510,1010967,1013045,1010706,1010712}.json
grep -E '^(1012969|1012970|1012924|1012929|1013574|1013588|1013364|1012863|1012533|1012955|1012736|1012988|1011510|1010967|1013045|1010706|1010712),' data/analysis/first_200/report_counts.csv
jq -r '.detail as $d|.detail.messages[]|select(.tag=="autogenerated:gerrit:newPatchSet" or .tag=="autogenerated:gerrit:newWipPatchSet" or (.tag==null and (.message|test(" comments?\\)"))))|[$d._number,.date[:16],.author._account_id,.message[:54]]|@tsv' data/{1012736,1011510,1012988,1012924,1012929,1012863}.json
````

## 160. Command · completed · exit 0

````text
jq -r '.detail as $d|[$d._number, $d.change_id, $d.created[:16], ($d.reviewer_updates|length),$d.current_revision_number,$d.insertions,$d.deletions]|@tsv' data/{1013574,1013588,1012924,1012929,1010967,1013045,1012863,1013364}.json
jq -r '.detail as $d| .comments[][] |[$d._number,.updated[:16],.author._account_id,.message[:110]]|@tsv' data/{1012924,1010967,1013045}.json
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -s '[.[]|.detail|[.change_id,.project,.branch,._number]]|group_by(.[0:2]) | map(select(length>1)) | map(map(.[1:]))'
head -201 data/analysis/first_200/report_counts.csv | tail -200 | cut -d, -f1 | sed -E 's|^([0-9]+)$|data/\1.json|' | xargs jq -s '[.[]|.detail |.owner._account_id as $oid | (.created[:19] | strptime("%Y-%m-%d %H:%M:%S")|mktime) as $ts| [.reviewer_updates[]|select(.state=="REVIEWER" and .updated_by._account_id==$oid and .reviewer._account_id!=$oid and .reviewer.tags==null and ((.updated[:19] |strptime("%Y-%m-%d %H:%M:%S")|mktime) - $ts <3600))| .reviewer._account_id]| unique | length]|group_by(.)|map({n:.[0],reports:length})'
````

## 161. Assistant update

````text
I found a useful comparison for the size hypothesis. Two changes had the same author, project, creation time, and four patch sets each. The 188-line change received eight comments, while the 19-line change received one. I also found a case where five comments came before the second patch set, which matters for interpreting revisions.
````

## 162. Command · completed · exit 0

````text
jq -r '.detail as $d|.detail.messages[]|select(.tag=="autogenerated:zuul:check" and ._revision_number==1)|[$d._number,.date[:16],.message[:95]]|@tsv' data/{1012924,1012929}.json; jq -r '.detail as $d | .comments[][] | select(.author._account_id!=$d.owner._account_id) | [$d._number,.message[:68]]|@tsv' data/{1012969,1012970}.json
````

## 163. Assistant reply

````text
I think change size and revision count are both strong starting points. After looking through the JSON files and the classified results, there are three additional factors worth investigating that we can measure with the data we're already collecting.

I'd frame the overall research question as:

> **Which characteristics of a code change and its review process are associated with the amount of human review feedback it receives?**

I'd propose the following five hypotheses.

## H1 — Larger code changes receive more review comments

**Hypothesis:** Changes involving more lines of code tend to receive more review comments.

### Reasoning

Larger changes provide more opportunities for reviewers to identify defects, question implementation decisions and suggest improvements.

However, extremely large changes might discourage detailed inspection, so the relationship could be nonlinear.

### Variables

| Variable | Source |
|---|---|
| Lines added | `detail.insertions` |
| Lines deleted | `detail.deletions` |
| Change size | Insertions + deletions |
| Review comments | `review_comment_count` |
| Inline comments | `inline_comment_count` |

### Statistical evaluation

- Calculate Spearman's rank correlation between change size and comment count.
- Compare comment distributions across change-size categories.
- Fit a negative binomial regression using log-transformed change size.
- Investigate whether the relationship levels off for very large changes.

### Individual case study

I found a particularly interesting pair in our sample.

| Characteristic | [1012969](./data/1012969.json) | [1012970](./data/1012970.json) |
|---|---:|---:|
| Project | starlingx/utilities | starlingx/utilities |
| Author ID | 35994 | 35994 |
| Created | Oct 29, 21:17 | Oct 29, 21:17 |
| Patch sets | 4 | 4 |
| Lines changed | 188 | 19 |
| Review comments | **8** | **1** |

Both changes even had the same two reviewers explicitly added by the author.

We could examine whether the larger change generated discussion because of its size, implementation complexity or particular design decisions.

### Potential biases

- Lines changed are an imperfect measure of complexity.
- Generated files, translations and dependency updates can substantially inflate change size.
- Gerrit's current insertions and deletions describe the final patch set. Reviewer feedback may have influenced that final size.

Ideally, we'd eventually collect the initial patch-set size as well.

---

## H2 — Changes with more revisions receive more review comments

**Hypothesis:** Changes that undergo more patch sets tend to accumulate more review comments.

### Reasoning

Each revision creates another opportunity for inspection. Reviewers may return to verify fixes, identify new issues or continue existing discussions.

### Variables

| Variable | Source |
|---|---|
| Latest patch-set number | `detail.current_revision_number` |
| Patch-set history | `detail.messages` |
| Comment revision | `patch_set` |
| Comment timestamp | `timestamp_utc` |
| Review comments | `review_comment_count` |

### Statistical evaluation

- Calculate Spearman's correlation.
- Compare reports with 1, 2, 3–4 and 5+ patch sets.
- Use count regression while accounting for change size and project.
- Examine how comments are distributed across successive patch sets.

### Individual case study

| Report | Patch sets | Review comments |
|---|---:|---:|
| [1002553](./data/1002553.json) | 1 | 6 |
| [1011510](./data/1011510.json) | 2 | 5 |
| [1012988](./data/1012988.json) | 4 | 14 |
| [1012736](./data/1012736.json) | 9 | 0 |

The last example is especially useful for investigating revisions caused by CI failures, rebasing or other maintenance activities.

### Potential biases

**Reverse causality is the biggest concern here.**

Consider report #1011510. Its actual timeline shows:

| Time (UTC) | Event |
|---|---|
| October 20, 16:21 | Patch set 1 uploaded |
| October 20, 17:32 | Reviewer submitted five comments |
| October 20, 19:23 | Patch set 2 uploaded |
| October 20, 19:25 | Author responded to the review |

Here, feedback appears to have prompted a revision.

I would therefore investigate both directions separately:

- Whether feedback on an earlier patch set is associated with a subsequent revision.
- Whether subsequent revisions receive additional feedback.

The timestamps we already have make this possible.

---

## H3 — Changes that initially fail CI receive more human review feedback

**Hypothesis:** Changes failing their first automated verification tend to receive more subsequent human review comments.

### Reasoning

A failed build may draw attention to implementation problems. Alternatively, reviewers may postpone reviewing changes until automated checks pass.

Both outcomes would be interesting.

### Variables

| Variable | Source |
|---|---|
| Initial CI result | Zuul messages |
| CI pipeline | `message.tag` |
| Verification result | `Verified+1` or `Verified-1` |
| CI timestamp | Message date |
| Subsequent human comments | Classified comment timestamps |

Although we've excluded bots from the primary metric, their messages are valuable explanatory data.

### Statistical evaluation

I checked the initial patch-set verification results in our 200-report sample.

| Initial Zuul check | Reports |
|---|---:|
| Passed | 125 |
| Failed | 41 |
| No matching initial check | 34 |

We could:

- Compare subsequent human comment counts between initially passing and failing changes.
- Use a Mann–Whitney U test for an exploratory comparison.
- Use logistic regression to examine whether a change receives any subsequent feedback.
- Use count regression for the number of subsequent comments.

Reports without a matching CI result should be treated separately.

### Individual case study

| Characteristic | [1012924](./data/1012924.json) | [1012929](./data/1012929.json) |
|---|---|---|
| Project | openstack/nova | openstack/nova |
| Branch | stable/2026.2 | stable/2026.1 |
| Change size | 103 | 103 |
| Patch sets | 1 | 1 |
| Initial CI result | Failed | Passed |
| Review comments | 1 | 0 |

These changes share the same Gerrit Change-Id and author.

Interestingly, the failed check was followed by a `recheck timeout` request, while the human feedback concerned API behaviour. This illustrates why inspecting individual conversations is important.

### Potential biases

- CI failures can result from unrelated infrastructure problems.
- More complicated changes may independently produce both failures and discussion.
- Different projects run different CI pipelines.
- A change can receive feedback before its first CI result.

We should measure feedback occurring after the initial CI result for this hypothesis.

---

## H4 — Explicitly requesting reviewers early increases the likelihood of receiving feedback

**Hypothesis:** Changes where the owner explicitly adds human reviewers shortly after submission are more likely to receive review comments.

### Reasoning

Actively requesting a review may increase visibility and direct the change towards developers familiar with the relevant implementation.

### Variables

Gerrit's `detail.reviewer_updates` contains particularly useful information for this.

| Variable | Source |
|---|---|
| Reviewer account | `reviewer._account_id` |
| Person adding the reviewer | `updated_by._account_id` |
| Time added | `updated` |
| Reviewer state | `state` |
| Change owner | `detail.owner._account_id` |

We can distinguish owner-requested reviewers from self-assigned reviewers and exclude automation accounts.

### Statistical evaluation

Define an early invitation as an owner explicitly adding a reviewer within the first hour.

In the current sample, I found 21 reports with at least one such recorded invitation.

We could compare:

- No early reviewer invitations.
- One early invitation.
- Two or more early invitations.

Use logistic regression for whether subsequent feedback occurs and count regression for its volume. We'd restrict this analysis to changes still open after the first hour and measure feedback from that point onward.

### Individual case study

| Report | Early reviewer invitations | Review comments |
|---|---:|---:|
| [1012533](./data/1012533.json) | 4 | 0 |
| [1012863](./data/1012863.json) | 2 | 5 |
| [1013364](./data/1013364.json) | 2 | 0 |

All three belong to `starlingx/test`.

We could investigate whether invited reviewers participated, voted without commenting or provided detailed feedback.

### Potential biases

- Authors may request more reviewers specifically because a change is difficult.
- Project conventions regarding reviewer assignment differ.
- Invitations may happen through external communication channels.
- Some reviewers become registered automatically after participating.

I'd avoid using our existing `unique_reviewer_count` as the main predictor. Since it's calculated from included comments, it has a built-in relationship with the outcome.

---

## H5 — Backported changes receive fewer review comments than original changes

**Hypothesis:** Changes backported to stable branches tend to receive less review discussion than their original implementations.

### Reasoning

Backports may benefit from feedback already provided during the original review. Reviewers may focus primarily on compatibility and regression risks.

Conversely, adapting a fix to an older branch may introduce additional complexity.

### Variables

| Variable | Source |
|---|---|
| Target branch | `detail.branch` |
| Shared change identifier | `detail.change_id` |
| Project | `detail.project` |
| Cherry-pick evidence | `detail.messages` |
| Change size | Insertions + deletions |
| Review comments | `review_comment_count` |

### Statistical evaluation

- Compare development-branch and stable-branch changes.
- Identify original and backported changes sharing the same project and Change-Id.
- Use paired comparisons, such as the Wilcoxon signed-rank test, where sufficient matched observations exist.
- Account for multiple backports of the same underlying change.

### Individual case study

| Characteristic | [1013574](./data/1013574.json) | [1013588](./data/1013588.json) |
|---|---|---|
| Project | openstack/mistral | openstack/mistral |
| Branch | master | stable/2026.2 |
| Change size | 102 | 102 |
| Patch sets | 1 | 1 |
| Review comments | 0 | 0 |

The second report explicitly records that it was cherry-picked from master.

We could investigate whether reviewers rely on earlier approvals and whether branch-specific modifications generate additional discussion.

### Potential biases

- Many original changes may have closed outside November.
- A stable-branch change isn't necessarily a backport.
- The same underlying change can appear multiple times, violating independence assumptions.
- Matching may produce an insufficient sample size. Only two original-to-stable Change-Id groups appeared in the first 200 reports.

I would consider this an exploratory hypothesis until we establish how many matched pairs exist.

---

## Recommended statistical framework

Given the 74% zero-comment rate in the preliminary sample, I would separate two research questions.

| Research question | Outcome | Suggested model |
|---|---|---|
| Does a report receive any feedback? | Zero versus at least one comment | Logistic regression |
| How much feedback does it receive once discussion begins? | Positive comment count | Zero-truncated negative binomial regression |

Together, these form a **hurdle model**.

This distinction could reveal interesting results. For example, larger changes might have a similar probability of receiving feedback as smaller changes, yet generate considerably more discussion once a reviewer engages.

We should reassess the distribution and model fit once the full dataset is available.

## Controlling for confounding factors

Several variables could influence multiple hypotheses.

| Factor | Why it matters |
|---|---|
| Project | Different review cultures and approval requirements |
| Change owner | Differences in experience, reputation and familiarity |
| Change type | Documentation, dependency updates, bug fixes and features require different levels of review |
| Branch | Development and maintenance workflows differ |
| Time available for review | Longer-lived changes have more opportunities to receive comments |
| Automated submissions | Release bots and translation updates may receive different treatment |

I'd account for project and author clustering where feasible. I'd also examine merged and abandoned reports separately as a sensitivity analysis.

We should be especially careful with review duration, final status and revision count. All three can themselves be influenced by feedback, so automatically including them as control variables could introduce bias.

## My recommended priorities

| Priority | Hypothesis | Data availability | Main concern |
|---|---|---|---|
| 1 | H1 — Change size | High | Final size differs from initial size |
| 2 | H2 — Revisions | High | Reverse causality |
| 3 | H3 — Initial CI failure | High | Infrastructure failures |
| 4 | H4 — Reviewer invitations | Moderate–high | Selection bias |
| 5 | H5 — Backports | Moderate | Matched sample size |

For the qualitative component, I'd select both supporting and contradictory cases for each hypothesis, preferably matched on project, change size and other relevant characteristics.

Finally, I'd report effect sizes and confidence intervals alongside statistical significance and account for multiple hypothesis testing.

**The most important limitation across this study is that zero qualifying comments does not mean zero code review.** A reviewer may thoroughly inspect a change and approve it without writing feedback. Our research measures observable written review discussion.

All five hypotheses can be investigated using our existing collection. No additional scripts or changes to the classifier were made.
````

## 164. Prompt

````text
I think the first 3 hypotheses are pretty solid. Lets focus on those for now and leave reviewer invitations and backports as optional

Before getting into the statistical analysis lets prepare the dataset with the variables we'll need

Write a separate script that extracts insertions, deletions, total lines changed, latest patch set number, initial CI result and the time of that result from the existing json files

For the CI part make sure we're taking the first actual Zuul check result on patch set 1 and counting how many review comments came after it. Keep missing CI results separate

Combine these with our existing report_counts.csv into a single analysis ready csv. Also include the review duration, project and status since we might need those later

Try it on the same 200 reports and show me some sample rows and any missing data or inconsistencies you come across

Lets hold off on testing the hypotheses for now
````

## 165. Assistant update

````text
I’ll check how Zuul records completed checks and how the classified comments link to each report. Then I’ll build a separate script, run it on the same 200 reports, and verify the merged CSV without testing the hypotheses.
````

## 166. Command · completed · exit 0

````text
pwd; git status --short --branch; ls -la; ls -lh data/analysis/first_200; head -n 2 data/analysis/first_200/report_counts.csv; head -n 1 data/analysis/first_200/classified_comments.csv; tail -n 2 data/download.log; cat list_changes.py; cat requirements.txt; .venv/bin/python --version
````

## 167. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
print('numbers',len(agg),len(audit),len(msgs))
print('ps 1 + tag combinations:',len(ps1),C(C(n for n,m in ps1).values()))
print('author',C(m['author']['_account_id'] for n,m in ps1))
print('all ps1 headers')
for k,v in C(tuple(m['message'].splitlines()[:3]) for n,m in ps1).items(): print(v,k)
print('first results that differ from normal')
for n,m in ps1:
 if not re.search('Build (succeeded|failed) \\(check pipeline\\)',m['message']): print(n,repr(m['message'][:275]))
print('no ps1 exact tag')
for n,d in changes.items():
 if n not in {s for s,_ in ps1}:
  print(n,d['status'],d['current_revision_number'],d['messages'][0].get('tag'), [(m['_revision_number'],m.get('tag')) for m in d['messages'] if m.get("author",{}).get("_account_id")==22348][:3])
print('missing required')
print({k:sum(d.get(k) is None for d in changes.values()) for k in ('insertions','deletions','current_revision_number','created','status','project')})
print('Any date type issues?', C(len(x['timestamp_utc']) for x in audit),C(len(r['created_utc']) for r in agg))
print('zero size',[(n,d['insertions'],d['deletions']) for n,d in changes.items() if not d['insertions']+d['deletions']])
print('post-close included',[(r['change_number'],r['timestamp_utc'],r['clean_text'][:40]) for r in audit if r['decision']=='included' and r['timestamp_utc']>next(s for s in agg if s['change_number']==r['change_number'])['closed_utc']])
print('missing ps_zuul',[(n,m['message'][:80]) for n,m in msgs if m.get('tag')==tag and not m.get('_revision_number')])
print('PS1 check untagged',[(n,m.get('tag'),m['message'][:85]) for n,m in msgs if m.get('author',{}).get('_account_id')==22348 and m.get('tag')!=tag and 'check pipeline' in m['message'] and m.get('_revision_number')==1])
PY
````

## 168. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
for n,m in ps1:
 if ('Build ' not in m['message'] or 'Verified' not in m['message'][:26] or '(2 comments)' in m['message'][:80] or n in ['1013454','1012121','1012924','1012988','1002553','1011510']):
  print(n, m['date'],m['id'][:9],repr(m['message'][:210]))
print('re-runs same ps1')
for n,count in C(n for n,m in ps1).items():
 if count<2:continue
 print(n,[(m['date'][:16],m['message'].split('\n\n')[0][12:],'build' if 'Build ' in m['message'] else 'other') for j,m in ps1 if n==j])
print('mismatched project or status times')
for r in agg:
 d=changes[r['change_number']]
 if any(r[k]!=d[k] for k in ['project','branch','status']) or r['created_utc']!=d['created'] or r['updated_utc']!=d['updated'] or r['closed_utc']!=d.get('submitted',r['closed_utc']): print(r['change_number'],r['status'],d['status'],r['updated_utc'],d['updated'])
 if d['current_revision_number']!=max(m.get('_revision_number',0) for m in d['messages']):print('inconsistent revision',d['_number'])
print('legacy fields at PS1',C(m['author'].get('name') for n,m in msgs if ('Build failed (check pipeline)' in m['message'] or 'Build succeeded (check pipeline)' in m['message']) and m.get('_revision_number')==1 and m.get('tag')!=tag))
print('included max timestamp decimals',C(r['timestamp_utc'][20:] for r in audit if r['decision']=='included').most_common(5))
print('check after closure',[(n,m['date'])for n,m in ps1 if m['date']>next(r['closed_utc'] for r in agg if r['change_number']==n)])

PY
````

## 169. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
first={}
for n,m in sorted(ps1,key=lambda t:t[1]['date']):
 if re.search(r'(?m)^Build (failed|succeeded) \(check pipeline\)',m['message']):first.setdefault(n,m['date'])
comments=co.defaultdict(list)
for r in audit:
 if r['decision']=='included':comments[r['change_number']].append(r['timestamp_utc'])
print('zero fields',[ (n,d['insertions'],d['deletions']) for n,d in changes.items() if d['insertions']==0 ][:10])
print('counts',C(('missing' if n not in first else 'before' if t<first[n] else 'after' if t>first[n] else 'tie') for n,times in comments.items() for t in times))
print('match samples missing with reviews',[(n,len(ts)) for n,ts in comments.items() if n not in first])
print('before or tie',[(n,len(ts),sum(t>first[n] for t in ts)) for n,ts in comments.items() if n in first and min(ts)<=first[n]])
print('ps1 build missing reasons',C('nonbuild' if any(k==n for k,m in ps1) else 'later check' if any(m.get('tag')==tag for m in d['messages']) else 'no exact tag' for n,d in changes.items() if n not in first))
print('temps',[(r['change_number'],r['review_comment_count'],r['project'],r['status']) for r in agg if r['change_number'] in ('1012121','1013454')])
PY
````

## 170. Assistant update

````text
I found two patch-set-1 `Verified-1` messages without a completed build. One reported a dependency problem before a later successful check, and the other reported a configuration error. I’ll use explicit Zuul check-pipeline build results and record why a result is missing. That changes the preliminary CI tally.
````

## 171. Command · completed · exit 0

````text
cat classify_comments.py | sed -n '230,350p'; head -n 2 data/analysis/first_200/classified_comments.csv | cut -c1-405; jq -r '.detail|[._number,.created,.submitted,.current_revision_number,.insertions,.deletions]|@tsv' data/{1013010,1008029,1013454,1011510,1012121,1012924,1010712,991103}.json
````

## 172. File edit · completed

````text
add $PROJECT/prepare_dataset.py
````

## 173. Command · completed · exit 0

````text
.venv/bin/python prepare_dataset.py; head -n 2 data/analysis/first_200/analysis_dataset.csv; git status --short; tail -n 2 data/download.log
````

## 174. Assistant update

````text
The CSV now has 200 rows, with 126 passes, 39 failures, and 35 missing initial results. I’ll cross-check the timestamps and counts against the raw messages, especially reports with reruns or comments that arrived before CI finished.
````

## 175. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
out=read('analysis_dataset.csv')
for r in out:
 if r['change_number'] in ('1011510','1012924','1013010','1013454','1012121','991103','1008029','1012127','1002553','1013413','1010706','1012988','1012263','1013426'):
  print(r['change_number'],r['project'],r['status'],r['insertions'],r['deletions'],r['total_lines_changed'],r['latest_patch_set_number'],r['review_duration_hours'],r['initial_ci_result'],r['initial_ci_timestamp_utc'][:19],r['review_comment_count'],r['post_ci_review_comment_count'])
print(C(r['ps1_check_result_count'] for r in out))
print('accepted',C((r['decision'],r['source'])for r in audit if r['decision']=='included'))
for n,d in changes.items():
 if n in ['1013010','1008029','1012121','1013454','1012924']:
  print(n,[(r['timestamp_utc'][:19],r['source'],r['patch_set']) for r in audit if r['change_number']==n and r['decision']=='included'])
print('earliest with later pass after failure',sum(len({m['message'].split('Build ',1)[1].split()[0] for j,m in ps1 if j==n and 'Build ' in m['message']})>1 for n in changes))
print('zero post count known',sum(r['post_ci_review_comment_count']=='0' for r in out))
print('missing count with comments',sum(int(r['review_comment_count']) for r in out if not r['post_ci_review_comment_count']))
print('after',sum(int(r['post_ci_review_comment_count'] or '0') for r in out))
PY
````

## 176. File edit · completed

````text
update $PROJECT/prepare_dataset.py
````

## 177. File edit · completed

````text
add $PROJECT/test_prepare_dataset.py
````

## 178. Command · completed · exit 0

````text
.venv/bin/python -m unittest -v test_prepare_dataset && .venv/bin/python prepare_dataset.py && .venv/bin/python -m unittest -q; git status --short; tail -1 data/download.log
````

## 179. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q test_prepare_dataset && .venv/bin/python prepare_dataset.py && .venv/bin/python -m unittest -q; git status --short; tail -1 data/download.log
````

## 180. Command · completed · exit 0

````text
cat prepare_dataset.py test_prepare_dataset.py; head -1 data/analysis/first_200/classified_comments.csv; head -2 data/analysis/first_200/analysis_dataset.csv; grep -A16 'def closed_at' list_changes.py
````

## 181. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
print(ps1[0][1]['author']);print(changes['1013010']['current_revision_number']);print([a['timestamp_utc'] for a in audit if a['change_number']=='1013010' and a['decision']=='included'])
PY
````

## 182. Assistant update

````text
All 20 tests passed. I’m now checking the CSV against the raw records for all 200 reports, including the 35 with multiple completed checks on patch set 1.
````

## 183. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv, json, collections as co, re, pathlib
from pathlib import Path
base=Path('data/analysis/first_200')
def read(filename):
 with (base/filename).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
agg=read('report_counts.csv')
audit=read('classified_comments.csv')
changes={r['change_number']:json.load(open('data/'+r['change_number']+'.json'))['detail'] for r in agg}
msgs=[(n,m) for n,d in changes.items() for m in d['messages']]
C=co.Counter
tag='autogenerated:zuul:check'
ps1=[(n,m) for n,m in msgs if m.get('tag')==tag and m.get('_revision_number')==1]
from datetime import datetime
from list_changes import closed_at
out=read('analysis_dataset.csv')
assert len(changes)==len(agg)==len(out)==200
summary=C()
for a,r in zip(agg,out):
    assert a.items() <= r.items()
    n=r["change_number"]
    d=changes[n]
    assert r['closed_utc']==closed_at(d) and r['created_utc']==d['created']
    dur=(datetime.fromisoformat(r['closed_utc'])-datetime.fromisoformat(d['created'])).total_seconds()/3600
    assert abs(dur-float(r['review_duration_hours']))<0.000001
    assert int(r['total_lines_changed'])==d['insertions']+d['deletions']
    assert int(r['latest_patch_set_number'])==max((m.get('_revision_number') or 0) for m in d['messages'])
    assert not r["data_quality_flags"]
    raw=json.load(open('data/'+n+'.json'))
    rec={('message',m["id"]):m['date'] for m in d['messages']}
    rec.update({('comment',c['id']):c['updated'] for lst in raw['comments'].values() for c in lst})
    included=[i for i in audit if i["change_number"]==n and i["decision"]=='included']
    times=[rec[i["source"],i["record_id"]] for i in included]
    assert times==[i['timestamp_utc'] for i in included]
    assert len(times)==int(r["review_comment_count"])
    summary.update(i["source"] for i in included)
    actual=sorted((m for m in d['messages'] if m.get('_revision_number')==1 and m.get('author',{}).get('username')=='zuul' and m.get('tag')==tag and ('Build succeeded (check pipeline).' in m['message'] or 'Build failed (check pipeline).' in m['message'])),key=lambda m:m['date'])
    assert len(actual)==int(r['ps1_check_result_count']),n
    summary[len(actual)]+=1
    if actual:
        first=actual[0]
        assert r['initial_ci_result']==('PASSED' if 'Build succeeded (check pipeline).' in first['message'] else 'FAILED')
        if r['initial_ci_result']=='FAILED' and any('Build succeeded (check pipeline).' in m['message'] for m in actual[1:]): summary['failed then passed']+=1
        assert (r["initial_ci_message_id"],r["initial_ci_timestamp_utc"])==(first["id"], first["date"])
        assert sum(t>first["date"] for t in times)==int(r['post_ci_review_comment_count'])
        summary.update('later' if t>first["date"] else 'early' if t<first['date'] else 'tie' for t in times)
    else:
        assert r['initial_ci_result']=='MISSING' and r['initial_ci_missing_reason']
        assert not any(r[k] for k in ('post_ci_review_comment_count','hours_to_initial_ci','initial_ci_timestamp_utc','initial_ci_message_id'))
        summary['unknown time relation']+=len(times)
    if n in ['1011510','1013010','1012121','1013454','991103','1010706','1012924']:
        print(*(r[k] for k in ['change_number','project','status','insertions','deletions','total_lines_changed','latest_patch_set_number','review_duration_hours','initial_ci_result','initial_ci_timestamp_utc','review_comment_count','post_ci_review_comment_count']))
print('Verified',len(out),C(r['status'] for r in out),summary)
PY
````

## 184. Assistant reply

````text
Created [prepare_dataset.py](./prepare_dataset.py) and generated the [analysis-ready CSV](./data/analysis/first_200/analysis_dataset.csv) for the same 200 reports.

All existing columns from `report_counts.csv` are preserved, including reports with zero review comments.

## 1. Dataset variables

| Variable | Definition |
|---|---|
| `insertions` | Lines added |
| `deletions` | Lines removed |
| `total_lines_changed` | Insertions + deletions |
| `latest_patch_set_number` | Latest revision number |
| `review_duration_hours` | Time between creation and final closure |
| `initial_ci_result` | PASSED, FAILED or MISSING |
| `initial_ci_timestamp_utc` | First completed Zuul check on patch set 1 |
| `hours_to_initial_ci` | Hours from creation to initial CI result |
| `review_comment_count` | All qualifying review comments |
| `post_ci_review_comment_count` | Qualifying review comments strictly after initial CI |
| `project` | OpenDev project |
| `status` | MERGED or ABANDONED |

I've also included the CI message ID, missing-result reason, number of completed checks on patch set 1 and data quality flags for verification.

## 2. Sample output

Selected columns from the generated CSV, with durations rounded for readability.

| Change | Status | Added | Deleted | Total | Latest PS | Duration (h) | Initial CI | Reviews | After CI |
|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| 1011510 | MERGED | 69 | 15 | 84 | 2 | 305.77 | PASSED | 5 | 5 |
| 1013010 | MERGED | 38 | 3 | 41 | 2 | 69.64 | FAILED | 3 | 2 |
| 1012121 | MERGED | 24 | 26 | 50 | 3 | 232.98 | PASSED | 2 | 2 |
| 1012924 | MERGED | 100 | 3 | 103 | 1 | 100.44 | FAILED | 1 | 1 |
| 1013454 | ABANDONED | 260 | 140 | 400 | 3 | 11.01 | MISSING | 1 | — |
| 991103 | ABANDONED | 0 | 376 | 376 | 8 | 3669.84 | MISSING | 3 | — |
| 1010706 | MERGED | 8 | 2 | 10 | 1 | 426.49 | PASSED | 0 | 0 |

## 3. Initial CI results

For a result to qualify, it must come from the OpenDev Zuul account, belong to patch set 1, have the `autogenerated:zuul:check` tag and explicitly report a completed build.

The earliest qualifying result is selected chronologically.

| Initial CI result | Reports | Percentage |
|---|---:|---:|
| PASSED | 126 | 63.0% |
| FAILED | 39 | 19.5% |
| MISSING | 35 | 17.5% |
| **Total** | **200** | **100%** |

### Why are 35 results missing?

| Reason | Reports |
|---|---:|
| Zuul checks only appeared on later patch sets | 28 |
| No matching Zuul check messages | 6 |
| Patch set 1 check without a completed build | 1 |

Missing CI results have blank timestamps and post-CI comment counts. This preserves the distinction between unavailable information and genuinely zero comments.

## 4. Interesting cases found

**[1013010](https://review.opendev.org/c/1013010) — Feedback before CI completed**

| Event | Timestamp (UTC) |
|---|---|
| First review comment | Oct 30, 09:25:22 |
| Initial CI failed | Oct 30, 10:09:26 |
| Second review comment | Oct 30, 10:57:41 |
| Third review comment | Oct 30, 10:57:41 |

This correctly produces three total review comments and two post-CI review comments.

**[1012924](https://review.opendev.org/c/1012924) — Failed initially, passed on recheck**

- October 29, 19:34 UTC — Build failed.
- October 30, 18:10 UTC — Build succeeded.

Both occurred on patch set 1. The initial result remains `FAILED`.

There were 35 reports with multiple completed checks on patch set 1, including 14 that initially failed and subsequently passed.

**[1013454](https://review.opendev.org/c/1013454) — Configuration error**

Zuul issued a `Verified-1` because of a configuration parsing error, without reporting a completed build. This is classified as `MISSING`.

This also explains a small correction to our preliminary CI counts. Two negative Zuul votes represented configuration or dependency problems, so relying on votes alone would have misclassified those reports.

## 5. Data quality checks

I cross-checked all 200 generated rows against the original JSON files and classified comments.

| Check | Result |
|---|---:|
| Unique reports | 200 |
| Merged | 172 |
| Abandoned | 28 |
| Missing insertion or deletion counts | 0 |
| Missing patch set numbers | 0 |
| Inconsistent closure timestamps | 0 |
| Inconsistent review counts | 0 |
| Review comments before initial CI | 2 |
| Review comments after initial CI | 127 |
| Review comments with unavailable initial CI | 8 |
| **Total review comments** | **137** |

All 20 automated tests passed, including six new [dataset preparation tests](./test_prepare_dataset.py).

One methodological limitation worth recording is that Gerrit's insertion and deletion counts describe the **latest revision**. We therefore have final change size, which may already reflect reviewer feedback. Similarly, review duration includes inactive periods between revisions. Both matter when we eventually interpret the hypotheses.

## 6. Running it again

For the current sample:

```bash
.venv/bin/python prepare_dataset.py
```

Once the full dataset has been downloaded and classified:

```bash
.venv/bin/python prepare_dataset.py \
  --csv data/analysis/all/report_counts.csv
```

The script automatically finds the corresponding classified comments and saves `analysis_dataset.csv` alongside the input CSV.

The raw JSON files remain untouched, the background download is continuing, and no hypothesis testing has been performed.
````

## 185. Prompt

````text
Lets start with the first hypothesis, whether larger code changes tend to receive more review comments

I think Spearman's correlation would make more sense here considering how skewed our data is

Also group the reports into reasonable categories based on lines changed and compare the mean, median and percentage of reports receiving feedback across those groups. Explain why you chose those thresholds

Generate a scatter plot and a box plot comparing the size groups. Maybe use a log scale for change size if that makes the scatter plot more readable

I'd also like to see a few actual reports that support the hypothesis and some that contradict it. Go through their discussions and see what might explain the difference

Use the same 200 reports for now and keep everything reusable for the full dataset. Lets focus on H1 only
````

## 186. Assistant update

````text
I’ll check the size distribution in the same 200 reports, choose groups that have enough observations to compare, and run Spearman’s correlation. Then I’ll read the discussions behind a few examples and counterexamples to see what the numbers leave out.
````

## 187. Command · completed · exit 0

````text
pwd; ls -la; ls -l data/analysis/first_200; cat requirements.txt; cat .gitignore; git status --short; .venv/bin/python --version; .venv/bin/python -m pip list | grep -E 'matplotlib|seaborn|scipy|numpy|pandas'; head -2 data/analysis/first_200/analysis_dataset.csv; tail -2 data/download.log
````

## 188. Command · completed · exit 0

````text
cat visualize_comments.py
````

## 189. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
print(s.describe(percentiles=[.1,.2,.25,.4,.5,.6,.75,.8,.9,.95,.99]));print(s.value_counts().head(20));print(pd.cut(s,[-1,0,4,9,10,19,24,39,49,50,74,99,100,149,199,249,399,499,999,1000000]).value_counts(sort=False))
print(r.value_counts().sort_index());print(d.closed_utc.iloc[[0,-1]]);print(d.project.nunique())
PY
````

## 190. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
print(s.rank().corr(r.rank()))
groups=pd.cut(s,[-1,9,49,99,199,np.inf])
print(d.groupby(groups).review_comment_count.agg(['size','mean','median','sum',lambda x:(x>0).sum(),lambda x:(x>0).mean(),'max']))
cols=['change_number','total_lines_changed','review_comment_count','author_reply_count','unique_reviewer_count','vote_only_count','project','status','subject']
print(d.loc[(s>=200)|(r>=3)|((r>0)&(s<=10)),cols].sort_values("total_lines_changed").to_string(index=False))
print(d.loc[(s<=9)&(r==0),cols].head(14).to_string(index=False))
PY
````

## 191. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
def view(*nums, maxlen=460):
 for n in nums:
    rep=d.loc[d.change_number==n].iloc[0]
    print('\n',n, rep['url'],rep.subject[:105],rep.total_lines_changed,rep.review_comment_count,rep.review_duration_hours)
    rows=c[c.change_number==n]
    print(rows.category.value_counts().to_dict())
    for a in rows.sort_values("timestamp_utc").itertuples():
        if a.category in ('bot','system','bot_comment','system_event','summary','duplicate'):continue
        print(a.decision[:1],a.category,'PS'+str(a.patch_set), a.file_path[-40:], a.line, ' '.join((a.clean_text or a.raw_text).split())[:maxlen])
view(1012533,1012955,1013364,1012736,1003148,1012973,984120,1010620,1013412)
PY
````

## 192. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
def view(*nums, maxlen=460):
 for n in nums:
    rep=d.loc[d.change_number==n].iloc[0]
    print('\n',n, rep['url'],rep.subject[:105],rep.total_lines_changed,rep.review_comment_count,rep.review_duration_hours)
    rows=c[c.change_number==n]
    print(rows.category.value_counts().to_dict())
    for a in rows.sort_values("timestamp_utc").itertuples():
        if a.category in ('bot','system','bot_comment','system_event','summary','duplicate'):continue
        print(a.decision[:1],a.category,'PS'+str(a.patch_set), a.file_path[-40:], a.line, ' '.join((a.clean_text or a.raw_text).split())[:maxlen])
view(1012988,1013163,1013137,1013245,1012969,maxlen=240)
print(d[s<10].subject.value_counts().head(10))
print(d.loc[s>=10,'review_comment_count'].rank().corr(s[s>=10].rank()))
print(d.loc[(s>=200)&(r==0),['subject','change_number']].to_string(index=False))
PY
````

## 193. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
print(d.groupby(pd.cut(s,[-1,9,49,99,199,np.inf])).review_comment_count.describe().to_string())
print(d[s<10].groupby('subject').review_comment_count.agg(['size','sum']).sort_values('size',ascending=False).head())
print(d.groupby(['total_lines_changed','review_comment_count']).size().value_counts())
print(d.loc[s>=10].review_comment_count.agg(['size','sum','mean']))
print(d.loc[s.between(50,99),['change_number','review_comment_count']].query('review_comment_count > 0'))
print(c.loc[(c.change_number==1012736)&(c.category=='system'),'raw_text'].str[:140].to_string(index=False))
PY
````

## 194. Assistant update

````text
The sample ranges from 1 to 2,574 lines, with 40 reports at exactly two lines. I’ll use five fixed size bands and keep the correlation on the original values. The first pass shows a weak positive association overall, but it nearly disappears among changes of 10 lines or more. I’ll label that second calculation as an exploratory check.
````

## 195. Command · completed · exit 0

````text
cat prepare_dataset.py | head -25; cat data/analysis/first_200/figures/descriptive_statistics.csv; ls -la data/analysis; command -v sips
````

## 196. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import time
t=time.time()
x,y=[(v.rank()*2-len(v)-1).to_numpy(dtype=np.int64) for v in [s,r]]
q=x@y; print(q/(np.linalg.norm(x)*np.linalg.norm(y)))
rng=np.random.default_rng(202611)
extreme=0
for start in range(0,99999,512):
  block=rng.permuted(np.broadcast_to(y,(min(99999-start,512),len(x))),axis=1)
  extreme+=np.count_nonzero(np.abs(block@x)>=abs(q))
print(extreme, (1+extreme)/100000, time.time()-t)
PY
````

## 197. File edit · completed

````text
add $PROJECT/analyze_h1.py
````

## 198. Command · completed · exit 0

````text
.venv/bin/python analyze_h1.py && for plot in size_boxplot size_scatter; do sips -Z 1250 "data/analysis/first_200/h1/$plot.png" --out "/tmp/h1_check_$plot.png" >/dev/null; done
````

## 199. Image inspected

````text
file:///tmp/h1_check_size_scatter.png
````

## 200. Image inspected

````text
file:///tmp/h1_check_size_boxplot.png
````

## 201. Assistant update

````text
The plots and group tables are ready. Every group has a median of zero, and one 73-line Nova change accounts for 14 of the 29 comments in its group. I also found two similarly sized changes in the same project with very different discussions, which makes a useful comparison for H1.
````

## 202. Command · completed · exit 0

````text
cat data/analysis/first_200/h1/*.csv; git status --short; ls -l data/analysis/first_200/h1; tail -1 data/download.log
````

## 203. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json
for n in [1012533,1012955,1013364,1003148,1012736,1010620,1012988,1012973,984120]:
   raw=json.load(open('data/'+str(n)+'.json'))
   a=raw['detail']
   comments={co["id"]:co for f in raw["comments"].values() for co in f}
   msgs={m['id']:m for m in a['messages']}
   rows=c[c.change_number==n]
   print(n,'raw comments',len(comments),'messages',len(msgs),a['status'])
   assert len(comments)+len(msgs)==len(rows)
   for row in rows.itertuples():
      rec=(comments if row.source=="comment" else msgs)[row.record_id]
      if row.decision=='included':
          print(row.patch_set, row.file_path,row.line,rec['message'].splitlines()[0][:58])
print(d.groupby('project').size().nlargest(5))
print(d.loc[(s<10)&d.subject.isin(['reno: Update master for unmaintained/2025.1','Update .gitreview for unmaintained/2025.1'])].review_comment_count.value_counts())
PY
````

## 204. File edit · completed

````text
update $PROJECT/analyze_h1.py
````

## 205. File edit · completed

````text
add $PROJECT/test_analyze_h1.py
````

## 206. Command · completed · exit 0

````text
.venv/bin/python analyze_h1.py && for plot in size_boxplot size_scatter; do sips -Z 1250 "data/analysis/first_200/h1/$plot.png" --out "/tmp/h1_check_$plot.png" >/dev/null; done
````

## 207. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q
````

## 208. Image inspected

````text
file:///tmp/h1_check_size_scatter.png
````

## 209. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import statistics
import csv
print("Spearman full",statistics.correlation(s.tolist(),r.tolist(),method='ranked'))
print("Spearman 10+",statistics.correlation(s[s>=10].tolist(),r[s>=10].tolist(),method='ranked'))
print(d.loc[d.change_number.isin([1012955,1012533,1013364,1013163,1012736,1003148,1012988,1010620,1012973,984120]),['change_number','project','review_comment_count','total_lines_changed','url']].to_string(index=False))
with open(base/'h1/size_groups.csv') as f:
 for row,(low,high) in zip(csv.DictReader(f),[(0,9),(10,49),(50,99),(100,199),(200,float('inf'))],strict=True):
    values=[row.review_comment_count for row in d.itertuples() if low<=row.total_lines_changed<=high]
    assert len(values)==int(row['reports']) and sum(values)==int(row['total_comments'])
    assert all(abs(i-float(row[key]))<1e-7 for i,key in zip([statistics.mean(values),statistics.median(values),100*sum(bool(i) for i in values)/len(values)],["mean","median","feedback_percent"]))
print('Totals and percentages verified')
PY
````

## 210. Assistant update

````text
I verified both correlations with Python’s independent rank-correlation function and checked all five group summaries against the source rows. All 25 tests pass. I’m saving the discussion notes with the figures so you can trace the examples back to their Gerrit threads.
````

## 211. File edit · completed

````text
add $PROJECT/data/analysis/first_200/h1/findings.md
````

## 212. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import tempfile, pathlib, re
from PIL import Image
import pandas as pd
from analyze_h1 import generate
p=pathlib.Path('data/analysis/first_200/h1')
for filename in p.glob('*.png'):
    with Image.open(filename) as im:
        print(filename,im.size,im.info.get('dpi'))
        im.verify()
for path in re.findall(r'\]\(([^)]+)\)',(p/'findings.md').read_text()):
    if not path.startswith('https://'):
        assert (p/path).is_file(),path
print('All local links work.')
with tempfile.TemporaryDirectory() as root:
    root=pathlib.Path(root)/'all'
    root.mkdir()
    dataset=root/'analysis_dataset.csv'
    pd.DataFrame({'change_number':[1,2,3,4],'total_lines_changed':[0,2,99,3200], 'review_comment_count':[2,0,0,4]}).to_csv(dataset,index=False)
    generate(dataset, root/'h1')
    assert len(list((root/'h1').iterdir()))==4
PY
git status --short; tail -1 data/download.log
````

## 213. Assistant reply

````text
# H1 — Do larger code changes receive more review comments?

**The first 200 reports show a weak positive correlation between change size and review comments.** However, the relationship appears to be largely driven by very small changes receiving little feedback.

## 1. Spearman's correlation

| Metric | Result |
|---|---:|
| Reports analyzed | 200 |
| Spearman's ρ | **0.2439** |
| Two-sided p-value | **0.0005** |
| Direction | Positive |
| Strength | Weak |

I used Spearman's correlation with average ranks for tied values and a permutation test with 99,999 iterations to calculate the p-value.

An interesting result emerged when I repeated the calculation excluding changes smaller than 10 lines.

| Sample | Reports | Spearman's ρ |
|---|---:|---:|
| All reports | 200 | 0.2439 |
| Changes of 10+ lines | 130 | −0.0046 |

The correlation essentially disappears in the second group. This exploratory finding suggests that the difference between tiny changes and everything else deserves particular attention.

## 2. Comparison by change size

| Lines changed | Reports | Mean comments | Median | Received feedback |
|---|---:|---:|---:|---:|
| 0–9 | 70 | 0.16 | 0 | 8.6% |
| 10–49 | 46 | 1.07 | 0 | 39.1% |
| 50–99 | 27 | 1.07 | 0 | 29.6% |
| 100–199 | 35 | 0.74 | 0 | 31.4% |
| 200+ | 22 | 1.00 | 0 | 40.9% |
| **Overall** | **200** | **0.69** | **0** | **26.0%** |

### Why these thresholds?

- **0–9** isolates very small edits. Forty reports changed exactly two lines.
- **10–49, 50–99 and 100–199** provide interpretable ranges with sufficient observations for descriptive comparisons.
- **200+** combines the relatively sparse upper end. Introducing another threshold at 500 would leave only nine reports in the largest group.

These thresholds are descriptive choices that we can reuse unchanged for the full dataset.

## 3. Visualizations

### Scatter plot

![Change size versus review comments](./data/analysis/first_200/h1/size_scatter.png)

I used a logarithmic horizontal axis because change sizes range from 1 to 2,574 lines. Larger markers represent multiple reports sharing the same coordinates.

### Box plot

![Review comments by change size](./data/analysis/first_200/h1/size_boxplot.png)

Every group has a median of zero. The orange diamonds represent means, which are influenced by a relatively small number of heavily discussed reports.

Both figures are saved at 300 DPI, measuring 3,600 × 2,100 pixels.

## 4. Actual case studies

### Examples consistent with H1

| Report | Lines | Comments |
|---|---:|---:|
| [1012533](https://review.opendev.org/c/starlingx/test/+/1012533) — Docker image lookup | 4 | 0 |
| [1013163](https://review.opendev.org/c/starlingx/integ/+/1013163) — Publish per-engine pin state | 362 | 3 |
| [1012955](https://review.opendev.org/c/starlingx/test/+/1012955) — Subcloud enrollment KPIs | 1,238 | 5 |

**1012955** is particularly interesting. A single reviewer raised five issues across multiple files, covering connection stability, assumptions about subcloud ordering, unnecessary return values and class organization.

One reviewer comment reads:

> We shouldn't use socket directly at the test case level. We should be using our SSH Library instead.

The author addressed all five comments.

Meanwhile, **1012533**, from the same project, received an approval without any written feedback.

This supports the idea that larger changes can expose more implementation decisions for reviewers to question.

### Examples contradicting H1

| Report | Lines | Comments |
|---|---:|---:|
| [1010620](https://review.opendev.org/c/openstack/mistral/+/1010620) — Fake RPC transport | 7 | 3 |
| [984120](https://review.opendev.org/c/openstack/horizon/+/984120) — Fix port list with trunks | 2 | 4 |
| [1012973](https://review.opendev.org/c/openstack/openstack-helm/+/1012973) — MariaDB provisioning | 2,574 | 0 |

**1010620 — Small change, significant behavioral concerns**

A reviewer identified a risk that restarting Mistral could interrupt an ongoing execution. The author acknowledged the concern and changed the implementation. Two additional comments addressed the revised code.

This illustrates how a small change can have substantial behavioral consequences.

**984120 — Feedback unrelated to code size**

Three comments suggested corrections to the commit message. The fourth described the change as a clean backport.

Our existing classification rules count these as feedback. This highlights a limitation of using comment volume as a measure of implementation complexity.

**1012973 — Largest change, zero comments**

The largest change in the sample received two approval votes but no qualifying written feedback. We cannot determine how thoroughly it was reviewed from the discussion history alone.

### An influential outlier

[1012988](https://review.opendev.org/c/openstack/nova/+/1012988) changed just **73 lines and received 14 comments**.

Reviewers discussed related changes, backporting and whether functional tests should be combined for efficiency or separated for clarity.

This single report accounts for 14 of the 29 comments in its size group. Excluding it would reduce that group's mean from 1.07 to 0.58.

I've retained it in the analysis.

## 5. Preliminary conclusion

I'd describe H1 as **partially supported by this sample**.

Very small changes receive considerably less feedback. Beyond that, increasing change size does not consistently correspond to increasing comment counts.

We should keep several limitations in mind:

- The sample covers only November 1–3 and was selected chronologically.
- Repeated maintenance changes may influence the correlation.
- Reports belonging to the same project may share review practices, which limits interpretation of the p-value.
- Final change size can itself be influenced by earlier reviewer feedback.
- Written comment counts cannot capture all review effort.

We should avoid drawing causal conclusions or generalizing to the entire month at this stage.

## 6. Files generated

| File | Purpose |
|---|---|
| [analyze_h1.py](./analyze_h1.py) | Reusable analysis and visualization script |
| [correlation.csv](./data/analysis/first_200/h1/correlation.csv) | Correlation results |
| [size_groups.csv](./data/analysis/first_200/h1/size_groups.csv) | Group statistics |
| [Scatter plot](./data/analysis/first_200/h1/size_scatter.png) | High-resolution PNG |
| [Box plot](./data/analysis/first_200/h1/size_boxplot.png) | High-resolution PNG |
| [Detailed findings and case studies](./data/analysis/first_200/h1/findings.md) | Saved analysis and discussion notes |
| [test_analyze_h1.py](./test_analyze_h1.py) | Automated tests |

All 25 tests passed.

Once the full analysis dataset is ready, we can rerun H1 using:

```bash
.venv/bin/python analyze_h1.py \
  --csv data/analysis/all/analysis_dataset.csv
```

The background download remains active, and H2 and H3 have been left untouched.
````

## 214. Prompt

````text
Interesting how the correlation almost disappears once we exclude the smaller changes. Lets revisit that when we have the full dataset

Moving on to H2 now, whether changes with more patch sets tend to receive more review comments

Follow a similar approach to H1 with Spearman's correlation, group comparisons and visualizations. Maybe group them into 1, 2, 3-4 and 5+ patch sets

One thing I'm particularly interested in here is the reverse causality issue. Are reports getting more comments because they have more revisions or are those revisions happening because of reviewer feedback?

Can we use the timestamps and patch set history to investigate that through a few actual reports? Also look for cases where there are multiple revisions but barely any human feedback and see whats going on there

Keep it consistent with the H1 analysis and use the same 200 reports for now
````

## 215. Assistant update

````text
I’ll use the same 200 reports and H1’s statistical method. For the timing question, I’ll check how Gerrit records patch set uploads, then compare those events with review comments and author replies to see which revisions we can link to feedback.
````

## 216. Command · completed · exit 0

````text
pwd; git status --short; ls; ls data/analysis/first_200; cat analyze_h1.py; tail -1 data/download.log
````

## 217. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
print(ps.value_counts().sort_index());print("sum",ps.sum(), "rho",ps.rank().corr(r.rank()))
print(d.groupby(group).review_comment_count.agg(['size','mean','median','sum',lambda x:(x>0).sum(),lambda x:(x>0).mean(),'max']))
print(d[ps>=5].sort_values('latest_patch_set_number',ascending=False).to_string(columns=['change_number','latest_patch_set_number','review_comment_count','author_comment_count','bot_comment_count','vote_only_count','project','status','subject'],index=False,max_colwidth=65))
print(changes[1010620].keys())
print(c['tag'].value_counts().head(35))
for m in changes[1010620]['messages']:
 print(m.get('id'), m['date'],m.get('_revision_number'),m.get('tag'),m['message'][:70].strip().replace('\n',' '))
PY
````

## 218. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
def show(*nums,limit=150):
 for n in nums:
  print('\n',n,changes[n]['subject'][:75])
  for row in c[c.change_number==n].sort_values("timestamp_utc",kind='stable').itertuples():
    if row.category=='summary':continue
    desc=(row.clean_text or row.raw_text).strip().replace('\n',' ')
    if row.category=='bot' and 'check pipeline' not in desc: continue
    print(row.timestamp_utc[:19], row.patch_set, row.category, desc[:85 if row.category in ('bot','system') else limit])
for n,h in changes.items():
 uploads=[m for m in h["messages"] if m.get("tag") in ('autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet')]
 if len(uploads)!=h['current_revision_number']: print(n,h['current_revision_number'],len(uploads))
print(q.patch_set.value_counts())
show(719363,1012736,1012674,997831,1012263,1012973)
PY
````

## 219. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
def show(*nums,limit=150):
 for n in nums:
  print('\n',n,changes[n]['subject'][:75])
  for row in c[c.change_number==n].sort_values("timestamp_utc",kind='stable').itertuples():
    if row.category=='summary':continue
    desc=(row.clean_text or row.raw_text).strip().replace('\n',' ')
    if row.category=='bot' and 'check pipeline' not in desc: continue
    print(row.timestamp_utc[:19], row.patch_set, row.category, desc[:85 if row.category in ('bot','system') else limit])
show(1012988,1010620,1012969,1003148,1010987,1011833,1012419,limit=175)
print(c[c.change_number==719363][['category','source','tag','patch_set','timestamp_utc']].to_string(index=False))
PY
````

## 220. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
tags=['autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet']
upl=c[(c.tag.isin(tags)) | ((c.tag=='') & (c.category=='system')& c.raw_text.str.match(r'Uploaded patch set |Published edit on patch set '))].copy()
upl.patch_set=upl.patch_set.astype(int)
print(len(upl),upl.tag.value_counts(),upl.category.value_counts())
print("counts",pd.crosstab(group,r))
iq=c[c.source=='message'].set_index(['change_number','record_id']).timestamp_utc.to_dict()
print('Time vs parent',co.Counter(('missing' if (a.change_number,a.change_message_id) not in iq else ('match' if iq[a.change_number,a.change_message_id]==a.timestamp_utc else 'differs')) for a in q[q.source=='comment'].itertuples()))
print('Review timestamps',q.groupby(['category','source']).size())
print('Issues',upl.groupby('change_number').timestamp_utc.nunique().sub(d.set_index('change_number').latest_patch_set_number).value_counts())
print('wip', len(upl.loc[upl.tag==tags[1]]))
print('flags',upl.raw_text.str.split('\n').str[0].str.replace(r'\d+','N', regex=True).value_counts().head(20))
print("uploads and comments tie",len(q.merge(upl,on=['change_number','timestamp_utc'])))
print('first=',sum(upl[upl.patch_set==1].set_index('change_number').timestamp_utc.sort_index()!=d.set_index('change_number').created_utc.sort_index()))
print(d.groupby(group).review_comment_count.agg(['size','sum','mean','median']))
print(ps[ps>1].rank().corr(r[ps>1].rank()))
PY
````

## 221. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
tags=['autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet']
upl=c[(c.tag.isin(tags)) | ((c.tag=='') & (c.category=='system')& c.raw_text.str.match(r'Uploaded patch set |Published edit on patch set '))].copy()
upl.patch_set=upl.patch_set.astype(int)
print(c[(c.change_number==719363)&(c.category=='system')][['raw_text','clean_text']].to_string(index=False))
print(c[(c.change_number==1010987)&(c.category=='system')][['raw_text','tag']].to_string(index=False))
print('vote only', d.loc[(ps>1)&(r==0),'vote_only_count'].value_counts())
print(d.loc[(ps==1)&(r>=2),['change_number','project','review_comment_count','subject']].to_string(index=False))
print(c[c.change_number==1011833].query('category in ["review","author"]')[['timestamp_utc','patch_set','category','clean_text']].to_string(index=False,max_colwidth=600))
PY
````

## 222. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
tags=['autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet']
upl=c[(c.tag.isin(tags)) | ((c.tag=='') & (c.category=='system')& c.clean_text.str.match(r'Uploaded patch set |Published edit on patch set '))].copy()
upl.patch_set=upl.patch_set.astype(int)
first=co.Counter(); counts=co.Counter(); buckets=co.defaultdict(list)
updated=[]
for a in d.itertuples():
 n=a.change_number
 us=upl.loc[upl.change_number==n].sort_values('patch_set')
 ts=us.timestamp_utc.tolist()
 cs=q[q.change_number==n].sort_values('timestamp_utc')
 assert us.patch_set.tolist()==list(range(1,a.latest_patch_set_number+1))
 assert ts==sorted(ts) and len(ts)==len(set(ts))
 assert all(t>ts[p-1] for p,t in zip(cs.patch_set,cs.timestamp_utc))
 if len(ts)==1:continue
 start= ('no_comments' if cs.empty else 'before_ps2' if cs.iloc[0].timestamp_utc <ts[1] else 'after_final' if cs.iloc[0].timestamp_utc>ts[-1] else 'before_final')
 first[start]+=1
 buckets[start].append(n)
 for i in range(1,len(ts)):
    events=cs[(cs.timestamp_utc>ts[i-1])&(cs.timestamp_utc<ts[i])]
    kind=('new_feedback' if len(events) else 'never' if cs.empty else 'none_yet' if cs.iloc[0].timestamp_utc>ts[i] else 'older_only')
    counts[kind]+=1
    updated.append((n,i+1,kind))
print(first,counts,buckets)
print('w discussions',len(set(n for n,i,k in updated if k=='new_feedback')))
print('latest ps vs targeted')
print(co.Counter(sum(1 for t in upl.loc[upl.change_number==row.change_number].timestamp_utc if t<row.timestamp_utc)-row.patch_set for row in q.itertuples()))
print(pd.crosstab(pd.DataFrame(updated)[1], pd.DataFrame(updated)[2]))
print(pd.crosstab(pd.Series([('1' if a.latest_patch_set_number==1 else '2' if a.latest_patch_set_number==2 else '3–4' if a.latest_patch_set_number<=4 else '5+') for a in d.itertuples()]),pd.Series([next((k for k,ns in buckets.items() if n in ns), "single") for n in d.change_number])).to_string())
print('wip >1',upl[(upl.tag==tags[1])&(upl.patch_set>1)].change_number.nunique())
print('WIP no review',len(set(upl[(upl.tag==tags[1])&(upl.patch_set>1)].change_number)&set(buckets['no_comments'])))
PY
````

## 223. Assistant update

````text
I found all 399 patch set uploads, including 11 older events that lacked modern Gerrit tags. Four comments were posted against earlier patch sets after a newer one was already available. I’ll use posting time to order events and keep the targeted patch set visible in the audit data.
````

## 224. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
tags=['autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet']
upl=c[(c.tag.isin(tags)) | ((c.tag=='') & (c.category=='system')& c.clean_text.str.match(r'Uploaded patch set |Published edit on patch set '))].copy()
upl.patch_set=upl.patch_set.astype(int)
first=co.Counter(); counts=co.Counter(); buckets=co.defaultdict(list)
updated=[]
for a in d.itertuples():
 n=a.change_number
 us=upl.loc[upl.change_number==n].sort_values('patch_set')
 ts=us.timestamp_utc.tolist()
 cs=q[q.change_number==n].sort_values('timestamp_utc')
 assert us.patch_set.tolist()==list(range(1,a.latest_patch_set_number+1))
 assert ts==sorted(ts) and len(ts)==len(set(ts))
 assert all(t>ts[p-1] for p,t in zip(cs.patch_set,cs.timestamp_utc))
 if len(ts)==1:continue
 start= ('no_comments' if cs.empty else 'before_ps2' if cs.iloc[0].timestamp_utc <ts[1] else 'after_final' if cs.iloc[0].timestamp_utc>ts[-1] else 'before_final')
 first[start]+=1
 buckets[start].append(n)
 for i in range(1,len(ts)):
    events=cs[(cs.timestamp_utc>ts[i-1])&(cs.timestamp_utc<ts[i])]
    kind=('new_feedback' if len(events) else 'never' if cs.empty else 'none_yet' if cs.iloc[0].timestamp_utc>ts[i] else 'older_only')
    counts[kind]+=1
    updated.append((n,i+1,kind))
print('later-target')
for a in q.itertuples():
 k=len([t for t in upl.loc[upl.change_number==a.change_number].timestamp_utc if t<a.timestamp_utc])
 if k!=a.patch_set: print(a.change_number,k,a.patch_set,a.timestamp_utc,a.clean_text[:90])
print('no comments')
sub=upl[(upl.patch_set>1)&(upl.change_number.isin(buckets['no_comments']))].copy()
for x in [sub.raw_text.str.contains('was rebased'),sub.raw_text.str.contains('Commit message was updated'),sub.tag==tags[1],(sub.tag==tags[1])|sub.raw_text.str.contains('Commit message was updated|was rebased')]:
 print(x.sum(),sub[x].change_number.nunique())
print('stats');from analyze_h1 import spearman,SIZE
print(spearman(d.assign(total_lines_changed=ps),99999))
print('comment ids that mismatch',((q.source=='comment')&(q.change_message_id=='')).sum())
PY
````

## 225. Command · completed · exit 0

````text
cat test_analyze_h1.py; grep -nE 'system|timestamp_utc|patch_set|P[Uu][Bb]|tag' classify_comments.py; git ls-files
````

## 226. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
print(pd.crosstab(r,ps))
print(d.loc[d.change_number.isin([1010987,1011833,1012736,719363,1012988,1010620,1012377,1012674,1002553]),['change_number','url']].to_string(index=False))
PY
````

## 227. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
f=Path("analyze_h1.py")
code=f.read_text()
stats=code[code.index('def spearman('):code.index('def scatter_plot(')]
box=code[code.index('def box_plot('):code.index('def generate(')]
common='''"""Shared rank analysis and group comparisons for written review feedback."""

import numpy as np

from visualize_comments import GRID, INK, METRIC, MUTED, TEAL, comment_axis, figure


PERMUTATIONS = 99_999
SEED = 202611


'''
shared_stats=stats.replace('def spearman(reports, permutations=0)', 'def spearman(reports, predictor, permutations=0)').replace('reports[[SIZE, METRIC]]','reports[[predictor, METRIC]]').replace('def group_summary(reports)', 'def group_summary(reports, group_column)').replace('groupby("size_group",','groupby(group_column,')
shared_box=box.replace('label, period):','label, period, *, title, unit):').replace('"Review comments by change size",','title,').replace('reports.size_group == name','reports[summary.index.name] == name').replace('labels.append(f"{name} lines  (n = {len(values):,})")','''suffix = unit if name == "1" else unit + "s"
        labels.append(f"{name} {suffix}  (n = {len(values):,})")''')
Path("review_analysis.py").write_text(common+shared_stats+shared_box.rstrip()+"\n")
code=code.replace('from visualize_comments import (','''import review_analysis as analysis
from review_analysis import PERMUTATIONS, SEED
from visualize_comments import (''').replace('GRID, INK, METRIC, MUTED, TEAL, comment_axis, dataset_label','GRID, INK, METRIC, MUTED, TEAL, dataset_label').replace('PERMUTATIONS = 99_999\nSEED = 202611\n','')
code=code.replace(stats,'''def spearman(reports, permutations=0):
    return analysis.spearman(reports, SIZE, permutations)


def group_summary(reports):
    return analysis.group_summary(reports, "size_group")


''').replace(box,'''def box_plot(reports, summary, label, period):
    return analysis.box_plot(reports, summary, label, period,
                             title="Review comments by change size", unit="line")


''')
f.write_text(code)
PY
cat review_analysis.py; git diff --stat
````

## 228. Assistant update

````text
The overall correlation is 0.403. Feedback was most common in the 3–4 patch set group, and the 5+ group has only 12 reports. I also found that 50 of the 88 reports with multiple patch sets had no qualifying comments, so I’ll separate those from reports where feedback arrived before or after an upload.
````

## 229. Command · completed · exit 0

````text
cat > analyze_h2.py <<'PY'
"""H2: Patch set count, written review comments and the order of events.

Read analysis_dataset.csv alongside its matching classified_comments.csv.
For the full dataset run python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv
"""

import argparse
import csv
import re
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd
import seaborn as sns

from prepare_dataset import utc
from review_analysis import PERMUTATIONS, SEED, box_plot, group_summary, spearman
from visualize_comments import (
    BLUE, GRID, INK, METRIC, MUTED, TEAL, dataset_label, figure, read_reports,
)


DEFAULT_CSV = Path("data/analysis/first_200/analysis_dataset.csv")
PATCHES = "latest_patch_set_number"
GROUP = "patch_set_group"
EDGES = (1, 2, 3, 5, np.inf)
LABELS = ("1", "2", "3–4", "5+")
UPLOAD = "autogenerated:gerrit:newPatchSet"
WIP = "autogenerated:gerrit:newWipPatchSet"
LEGACY = re.compile(
    r"(?:Uploaded patch set \d+|Published edit on patch set \d+|Patch Set \d+ was rebased)"
    r"(?:[.: ]|$)", re.I
)
TIMING_LABELS = {
    "before_second": "Before patch set 2",
    "between_second_and_final": "After patch set 2, before final",
    "after_final": "After the final upload",
    "no_feedback": "No written feedback",
}


def load_data(path):
    reports = read_reports(path)
    if PATCHES not in reports or "change_number" not in reports:
        raise ValueError(f"Expected change_number and {PATCHES} in analysis_dataset.csv")
    patches = pd.to_numeric(reports[PATCHES], errors="coerce")
    if not np.isfinite(patches).all() or (patches < 1).any() or (patches % 1 != 0).any():
        raise ValueError(f"{PATCHES} must contain positive integers without gaps")
    reports[PATCHES] = patches.astype(int)
    reports[GROUP] = pd.cut(patches, EDGES, right=False, labels=LABELS)
    return reports


def event_type(row):
    # Only classified feedback enters the outcome. Author posts provide context.
    if row["decision"] == "included":
        return "review"
    if row["category"] == "author":
        return "author"
    if row["source"] == "message":
        if row["tag"] in (UPLOAD, WIP):
            return "upload"
        if not row["tag"] and row["category"] == "system" and LEGACY.match(row["clean_text"]):
            return "upload"
    return None


def read_events(path):
    events = defaultdict(list)
    seen = set()
    csv.field_size_limit(32 * 1024 * 1024)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            kind = event_type(row)
            if not kind:
                continue
            number = int(row["change_number"])
            key = number, row["source"], row["record_id"]
            if key in seen:
                raise ValueError(f"Duplicate event {key}")
            seen.add(key)
            # For a published edit or rebase the text can name the previous
            # patch set. Gerrit's event revision identifies the new one.
            events[number].append(dict(
                change_number=number, timestamp_utc=utc(row["timestamp_utc"]),
                event=kind, patch_set=int(row["patch_set"]) if row["patch_set"] else None,
                source=row["source"], record_id=row["record_id"], in_reply_to=row["in_reply_to"],
                tag=row["tag"], text=row["clean_text"].partition("\n")[0] if kind == "upload"
                else row["clean_text"],
            ))
    return events


def timing_issue(uploads, reviews, expected):
    if [u["patch_set"] for u in uploads] != list(range(1, expected + 1)):
        return "missing_duplicate_or_unordered_uploads"
    times = [u["timestamp_utc"] for u in uploads]
    if len(set(times)) != len(times):
        return "tied_uploads"
    for review in reviews:
        when, target = review["timestamp_utc"], review["patch_set"]
        if when in times:
            return "review_tied_with_upload"
        if when < times[0] or (target is not None and
                               (not 1 <= target <= expected or when < times[target - 1])):
            return "review_before_target_upload"
    return ""


def trace(report, events):
    """Compare events in UTC. Never infer the time of a comment from its target."""
    events.sort(key=lambda e: e["timestamp_utc"])
    uploads = [e for e in events if e["event"] == "upload"]
    reviews = [e for e in events if e["event"] == "review"]
    if len(reviews) != report[METRIC]:
        raise ValueError(f"Review count mismatch for change {report['change_number']}")
    n = report[PATCHES]
    issue = timing_issue(uploads, reviews, n)
    result = dict(change_number=report["change_number"], latest_patch_set_number=n,
                  review_comment_count=len(reviews), uploads_found=len(uploads),
                  first_review_utc=reviews[0]["timestamp_utc"] if reviews else None,
                  first_review_timing="unknown", timing_issue=issue)
    if issue:
        return result  # Retain the report in H2, exclude ambiguous order from timing only.

    times = [u["timestamp_utc"] for u in uploads]
    if n == 1:
        timing = "single_patch_set"
    elif not reviews:
        timing = "no_feedback"
    elif result["first_review_utc"] < times[1]:
        timing = "before_second"
    elif result["first_review_utc"] < times[-1]:
        timing = "between_second_and_final"
    else:
        timing = "after_final"

    active = total = fresh = late = 0
    for event in events:
        if event["event"] == "upload":
            active = event["patch_set"]
            if active > 1:
                event["new_reviews_since_previous_upload"] = fresh
                event["prior_feedback"] = ("new" if fresh else "earlier_only" if total else "none_yet")
            fresh = 0
        elif event["event"] == "review":
            event["latest_patch_set_when_posted"] = active
            late += int(event["patch_set"] is not None and event["patch_set"] < active)
            fresh += 1
            total += 1

    revisions = uploads[1:]
    result.update(
        first_review_timing=timing, second_upload_utc=times[1] if n > 1 else None,
        final_upload_utc=times[-1], reviews_targeting_older_patch_sets=late,
        revisions_with_new_feedback=sum(u["prior_feedback"] == "new" for u in revisions),
        revisions_with_earlier_feedback_only=sum(u["prior_feedback"] == "earlier_only" for u in revisions),
        revisions_without_prior_feedback=sum(u["prior_feedback"] == "none_yet" for u in revisions),
        wip_revisions=sum(u["tag"] == WIP for u in revisions),
        rebase_notices=sum("was rebased" in u["text"].lower() for u in revisions),
        commit_message_updates=sum("commit message was updated" in u["text"].lower() for u in revisions),
    )
    return result


def analyze_history(reports, path):
    events = read_events(path)
    if events.keys() - set(reports.change_number):
        raise ValueError("Classified events include reports outside the analysis dataset")
    timing, audit = [], []
    for report in reports.to_dict("records"):
        history = events[report["change_number"]]
        timing.append(trace(report, history))
        audit.extend(history)
    return pd.DataFrame(timing), pd.DataFrame(audit)


def scatter_plot(reports, rho, label, period):
    n, peak = reports[PATCHES].max(), max(1, reports[METRIC].max())
    compact = peak > 17 or n > 26
    subtitle = f"Spearman’s ρ = {rho:.3f}" if np.isfinite(rho) else "Spearman’s ρ is undefined"
    note = ("Marker size increases with the number of reports at each point." if compact else
            "A dot represents one report. Numbers show how many reports share the same coordinates.")
    fig, ax = figure(
        "Patch sets and review comments",
        f"{subtitle}  •  {(reports[METRIC] == 0).sum():,} of {len(reports):,} reports received no written feedback.",
        label, period, note + " Dashed lines mark group boundaries.",
    )
    for edge in EDGES[1:-1]:
        if edge <= n:
            ax.axvline(edge - 0.5, color="#AABFC7", lw=1, ls=(0, (4, 4)), zorder=0)
    points = reports.groupby([PATCHES, METRIC]).size()
    for (x, y), count in points.items():
        if compact:
            ax.scatter(x, y, s=20 + 48 * np.log2(count), color=TEAL, alpha=0.68, linewidth=0)
        elif count == 1:
            ax.scatter(x, y, s=45, color=TEAL, linewidth=0)
        else:
            ax.text(x, y, f"{count:,}", ha="center", va="center", weight="bold", size=9,
                    color="white", bbox=dict(boxstyle="round,pad=0.23", fc=TEAL, ec="none"))
    ax.set_xlim(0.5, n + 0.5)
    ax.set_ylim(-max(0.8, peak * 0.06), peak + max(0.8, peak * 0.06))
    if n <= 20:
        ax.set_xticks(range(1, n + 1))
    else:
        ax.xaxis.set_major_locator(MaxNLocator(nbins=15, integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=9, integer=True))
    ax.set_yticks([tick for tick in ax.get_yticks() if 0 <= tick <= peak])
    ax.grid(axis="y", color=GRID)
    ax.set_xlabel("Patch sets per report, including the initial upload", color=INK, labelpad=10)
    ax.set_ylabel("Review comments per report", color=INK, labelpad=9)
    return fig


def timing_plot(timing, label, period):
    multi = timing.loc[timing[PATCHES] > 1]
    values = multi.first_review_timing.value_counts().reindex(TIMING_LABELS, fill_value=0)
    n = values.sum()
    fig, ax = figure(
        "When did reviewers first comment?",
        f"{n:,} reports with multiple patch sets and clear event order. "
        f"{len(multi) - n:,} excluded for incomplete or ambiguous timing.",
        label, period,
        "Only qualifying review comments count. Posting time determines the order, even for replies on older patch sets.",
        left=0.315,
    )
    if not n:
        ax.set_axis_off()
        return fig
    y = np.arange(len(values))
    ax.barh(y, values, color=[TEAL, TEAL, BLUE, "#8494A5"], height=0.56)
    for i, count in enumerate(values):
        ax.annotate(f"{count:,}   ({count / n:.1%})", (count, i), xytext=(8, 0),
                    textcoords="offset points", va="center", size=12, weight="bold", color=INK)
    ax.set_yticks(y, list(TIMING_LABELS.values()))
    ax.set_ylim(len(values) - 0.5, -0.5)
    ax.set_xlim(0, values.max() * 1.32)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=7, integer=True))
    ax.grid(axis="x", color=GRID)
    ax.set_xlabel("Number of reports", color=INK, labelpad=10)
    return fig


def generate(path, output):
    reports = load_data(path)
    timing, audit = analyze_history(reports, path.with_name("classified_comments.csv"))
    label = dataset_label(path, len(reports))
    period = ""
    if "closed_utc" in reports:
        dates = pd.to_datetime(reports.closed_utc, utc=True)
        period = f"   /   {dates.min():%d %b %Y} – {dates.max():%d %b %Y} UTC".upper()

    rho, p = spearman(reports, PATCHES, PERMUTATIONS)
    multi = reports[reports[PATCHES] > 1]
    sensitivity, _ = spearman(multi, PATCHES)
    results = pd.DataFrame([
        dict(scope="all_reports", reports=len(reports), spearman_rho=rho, p_two_sided=p,
             permutations=PERMUTATIONS, seed=SEED),
        dict(scope="exploratory_multiple_patch_sets", reports=len(multi), spearman_rho=sensitivity),
    ])
    summary = group_summary(reports, GROUP)
    output.mkdir(parents=True, exist_ok=True)
    for name, table in [("correlation", results), ("patch_set_groups", summary.reset_index()),
                        ("report_timing", timing), ("event_timeline", audit)]:
        table.insert(0, "dataset", label)
        table.to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
    print(results.drop(columns="dataset").to_string(index=False))
    print(summary.to_string())
    print(timing.first_review_timing.value_counts().to_string())

    sns.set_theme(style="white", font="DejaVu Sans")
    for name, fig in [
        ("patch_set_scatter", scatter_plot(reports, rho, label, period)),
        ("patch_set_boxplot", box_plot(reports, summary, label, period,
                                      title="Review comments by patch set count", unit="patch set")),
        ("first_feedback", timing_plot(timing, label, period)),
    ]:
        fig.savefig(output / f"{name}.png", dpi=300, facecolor="white")
        plt.close(fig)
    print(f"Saved H2 results in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input analysis_dataset.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: h2/ beside the analysis dataset")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "h2")
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.exit(1, f"H2 analysis stopped: {error}\n")
PY
.venv/bin/python analyze_h2.py
````

## 230. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h2/patch_set_scatter.png --out /tmp/h2_check_patch_set_scatter.png
````

## 231. Image inspected

````text
file:///tmp/h2_check_patch_set_scatter.png
````

## 232. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h2/patch_set_boxplot.png --out /tmp/h2_check_patch_set_boxplot.png
````

## 233. Image inspected

````text
file:///tmp/h2_check_patch_set_boxplot.png
````

## 234. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h2/first_feedback.png --out /tmp/h2_check_first_feedback.png
````

## 235. Image inspected

````text
file:///tmp/h2_check_first_feedback.png
````

## 236. Command · completed · exit 0

````text
head -4 data/analysis/first_200/h2/event_timeline.csv; head -4 data/analysis/first_200/h2/report_timing.csv; cat data/analysis/first_200/h2/{correlation,patch_set_groups}.csv; git status --short; tail -1 data/download.log
````

## 237. Assistant update

````text
The timelines show both sequences. In one seven-patch-set change, the author explicitly credited a reviewer for the fix in patch set 2, then Gerrit recorded four later rebases. In another, all seven uploads happened before the first reviewer comment. I’ll verify the event counts against the raw JSON and check that the shared analysis code still reproduces H1.
````

## 238. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from tempfile import TemporaryDirectory
from pathlib import Path
import analyze_h1
with TemporaryDirectory() as folder:
    out = Path(folder)
    analyze_h1.generate(analyze_h1.DEFAULT_CSV, out)
    for f in out.iterdir():
        print("H1 identical output", f.name, f.read_bytes() == (analyze_h1.DEFAULT_CSV.parent / "h1" / f.name).read_bytes())
PY
````

## 239. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
import statistics as st
from bisect import bisect_left
from collections import Counter
tim=pd.read_csv(base/'h2/report_timing.csv',keep_default_na=False).set_index('change_number')
evt=pd.read_csv(base/'h2/event_timeline.csv',keep_default_na=False)
assert set(tim.index) == set(d.change_number) and len(tim)==200
assert all(tim.timing_issue=="")
print('independent spearman', st.correlation(ps.tolist(),r.tolist(),method='ranked'), st.correlation(ps[ps>1].tolist(),r[ps>1].tolist(),method='ranked'))
first=Counter()
counts=Counter()
for n,h in changes.items():
 raw=json.loads(Path(f'data/{n}.json').read_text())
 records={('comment',a['id']):a['updated'] for lst in raw['comments'].values() for a in lst}
 records.update({('message',x['id']):x['date'] for x in h['messages']})
 us = [min(x['date'] for x in h['messages'] if x.get('_revision_number')==i) for i in range(1,h['current_revision_number']+1)]
 assert us[0]==h['created']
 es=evt[evt.change_number==n]
 for a in es.itertuples():
    assert pd.Timestamp(records[a.source,a.record_id],tz='UTC')==pd.Timestamp(a.timestamp_utc)
 assert us==[records[a.source,a.record_id] for a in es[es.event=='upload'].itertuples()]
 qs=q[q.change_number==n]
 assert set(qs.record_id)==set(es[es.event=='review'].record_id)
 times=sorted(records[a.source,a.record_id] for a in qs.itertuples())
 assert len(times)==tim.loc[n,'review_comment_count']
 for a in es[es.event=='review'].itertuples():assert bisect_left(us,records[a.source,a.record_id])==int(a.latest_patch_set_when_posted)
 if len(us)<2:continue
 ix=bisect_left(us,times[0]) if times else 0
 mark='no_feedback' if not ix else 'before_second' if ix==1 else 'after_final' if ix==len(us) else 'between_second_and_final'
 assert mark==tim.loc[n,'first_review_timing']
 first[mark]+=1
 for i in range(1,len(us)):
    new=bisect_left(times,us[i])-bisect_left(times,us[i-1])
    flags='new' if new else 'earlier_only' if bisect_left(times,us[i-1]) else 'none_yet'
    row=es[(es.patch_set==i+1)&(es.event=='upload')].iloc[0]
    assert row['prior_feedback']==flags and int(row['new_reviews_since_previous_upload'])==new
    counts[flags]+=1
print('all timestamps match raw history', evt.event.value_counts().to_dict(),first,counts)
print('multi with zero reviews',tim.loc[tim.first_review_timing=='no_feedback',['wip_revisions','rebase_notices','commit_message_updates']].gt(0).any(axis=1).sum())
print(tim.loc[[1010620,1011833,1010987,1012988,1012736,719363,1012377,1012674]].drop(columns=['dataset']).to_string())
PY
````

## 240. Command · completed · exit 0

````text
cat > test_analyze_h2.py <<'PY'
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analyze_h2 import (
    GROUP, LABELS, METRIC, PATCHES, UPLOAD, WIP, event_type,
    group_summary, load_data, spearman, trace,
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


if __name__ == "__main__":
    unittest.main()
PY
.venv/bin/python -m unittest -q; git diff --check
````

## 241. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
def show(*nums,limit=150):
 for n in nums:
  print('\n',n,changes[n]['subject'][:75])
  for row in c[c.change_number==n].sort_values("timestamp_utc",kind='stable').itertuples():
    if row.category=='summary':continue
    desc=(row.clean_text or row.raw_text).strip().replace('\n',' ')
    if row.category=='bot' and 'check pipeline' not in desc: continue
    print(row.timestamp_utc[:19], row.patch_set, row.category, desc[:85 if row.category in ('bot','system') else limit])
show(935565,1012377,1002553,limit=240)
print("selected replies")
print(c[(c.change_number==1010620)&(c.category=='author')].clean_text.iloc[0][:750])
PY
````

## 242. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
print(d.loc[d.change_number.isin([935565,1010987,1011833,1012736,719363,1012988,1010620,1012377,1012674,1002553]),['change_number','url','status']].to_string(index=False))
print('transition overlap')
t=pd.read_csv(base/'h2/report_timing.csv')
print(pd.crosstab(t.first_review_timing,t.revisions_with_new_feedback))
print(t.loc[t.first_review_timing=='no_feedback',['rebase_notices','wip_revisions','commit_message_updates']].gt(0).sum())
print(d[d.latest_patch_set_number>=5][['review_comment_count','change_number']].value_counts())
PY
````

## 243. File edit · completed

````text
update $PROJECT/analyze_h2.py
````

## 244. File edit · completed

````text
update $PROJECT/test_analyze_h2.py
````

## 245. Command · completed · exit 0

````text
.venv/bin/python analyze_h2.py && cat data/analysis/first_200/h2/timing_summary.csv; .venv/bin/python -m unittest -q; git status --short; git diff --check
````

## 246. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h2/first_feedback.png --out /tmp/h2_check_first_feedback.png
````

## 247. Image inspected

````text
file:///tmp/h2_check_first_feedback.png
````

## 248. Assistant update

````text
All 643 events in the timeline match the raw JSON, and all 32 tests pass. I also reran H1 in a temporary folder and confirmed that both CSVs and both plots were byte-for-byte identical. I’m writing up the case studies with UTC timestamps and links to the original discussions.
````

## 249. File edit · completed

````text
add $PROJECT/data/analysis/first_200/h2/findings.md
````

## 250. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']
import statistics
from PIL import Image
path=base/'h2'
for ppm in path.glob('*.png'):
    with Image.open(ppm) as im:
        print(ppm.name,im.size,im.info['dpi'])
        im.verify()
for ref in re.findall(r'\]\(([^)]+)\)',(path/'findings.md').read_text()):
    if ref.startswith('https:'): assert ref in set(d.url)
    else: assert (path/ref).is_file(),ref
groups=pd.read_csv(path/'patch_set_groups.csv')
for row,(a,b) in zip(groups.itertuples(),[(1,1),(2,2),(3,4),(5,np.inf)],strict=True):
    values=r[ps.between(a,b)].tolist()
    assert len(values)==row.reports and sum(values)==row.total_comments and sum(bool(x) for x in values)==row.with_feedback
    assert np.isclose(row.mean,statistics.mean(values)) and np.isclose(row.median,statistics.median(values)) and np.isclose(row.feedback_percent,100*row.with_feedback/len(values))
print('Group values and links verified')
print('timeline rows',len(pd.read_csv(path/'event_timeline.csv')))
print('timing table',pd.read_csv(path/'timing_summary.csv').groupby('unit')['count'].sum().to_dict())
PY
````

## 251. Command · completed · exit 0

````text
git diff --check; git status --short; ls -la data/analysis/first_200/h2; tail -1 data/download.log
````

## 252. Assistant reply

````text
# H2 — Do changes with more patch sets receive more review comments?

**The first 200 reports show a moderate positive correlation between patch set count and review comments.** The relationship is stronger than the one we observed for H1.

The timeline analysis also uncovered several cases where reviewer feedback directly influenced subsequent revisions.

## 1. Spearman's correlation

I used the same methodology as H1, including average ranks for tied values and 99,999 permutations for the significance test.

| Metric | Result |
|---|---:|
| Reports analyzed | 200 |
| Total patch sets | 399 |
| Spearman's ρ | **0.4035** |
| Two-sided p-value | **0.00001** |
| Direction | Positive |
| Strength | Moderate |

I also performed an exploratory check similar to H1.

| Sample | Reports | Spearman's ρ |
|---|---:|---:|
| All reports | 200 | 0.4035 |
| Reports with multiple patch sets | 88 | 0.2294 |

The correlation weakens when we exclude single-patch-set reports, although a positive relationship remains.

## 2. Comparison by patch set count

I used your suggested groups. They distinguish initial submissions, single revisions and changes undergoing several revisions. Combining everything above four patch sets also avoids creating extremely small groups.

| Patch sets | Reports | Mean comments | Median | Received feedback |
|---|---:|---:|---:|---:|
| 1 | 112 | 0.22 | 0 | 12.5% |
| 2 | 38 | 0.79 | 0 | 26.3% |
| 3–4 | 38 | 1.79 | 1 | 57.9% |
| 5+ | 12 | 1.17 | 0.5 | 50.0% |
| **Overall** | **200** | **0.69** | **0** | **26.0%** |

The most interesting observation is that reports with 3–4 patch sets received the most feedback. The decrease in the 5+ group deserves further investigation once we have more observations.

### Scatter plot

![Patch sets versus review comments](./data/analysis/first_200/h2/patch_set_scatter.png)

### Box plot

![Review comments by patch set count](./data/analysis/first_200/h2/patch_set_boxplot.png)

## 3. Investigating reverse causality

This is where the analysis becomes particularly interesting.

I reconstructed the upload history of all 200 reports using Gerrit's system messages and compared each upload timestamp with the timestamps of qualifying review comments.

Four comments were posted against older patch sets after a newer revision was already available. Using timestamps prevents us from incorrectly ordering those events.

### When did the first review comment arrive?

Among the 88 reports with multiple patch sets:

| First qualifying feedback | Reports | Percentage |
|---|---:|---:|
| Before patch set 2 | 15 | 17.0% |
| After patch set 2 but before the final upload | 16 | 18.2% |
| After the final upload | 7 | 8.0% |
| No qualifying feedback | 50 | 56.8% |

![Timing of first reviewer feedback](./data/analysis/first_200/h2/first_feedback.png)

Of the 38 revised reports that received feedback, **31 (81.6%) received feedback before at least one subsequent revision.**

However, only 15 of all 88 revised reports received feedback before their first revision.

### What happened before each individual revision?

Excluding the initial upload of every report leaves 199 subsequent revisions.

| Feedback history before upload | Revisions | Percentage |
|---|---:|---:|
| No feedback received yet | 149 | 74.9% |
| New feedback since the previous upload | 38 | 19.1% |
| Earlier feedback, but no new comments | 12 | 6.0% |

This suggests that a substantial proportion of revisions occur independently of recorded written reviewer feedback.

We need the actual discussions to understand which of the remaining revisions were influenced by reviewers.

## 4. Case studies showing feedback leading to revisions

### [1010620 — Mistral unit tests](https://review.opendev.org/c/openstack/mistral/+/1010620)

**3 patch sets · 3 review comments**

| Timestamp (UTC) | Event |
|---|---|
| Oct 15, 09:11 | Patch set 1 uploaded |
| Oct 16, 14:21 | Reviewer raises concerns about interrupted executions during restarts |
| Oct 23, 12:16 | Patch set 2 uploaded |
| Oct 23, 15:38 | Author confirms implementing the reviewer's suggestion |
| Oct 23, 16:02 | Reviewer provides two additional comments |
| Nov 2, 09:50 | Author marks both comments as done |
| Nov 2, 09:50 | Patch set 3 uploaded nine seconds later |

The author explicitly acknowledged the original concern:

> You're right — making the thread a daemon could leave an execution in a middle state at restart, so I dropped it in the new patch set.

This provides strong evidence of reverse causality. Reviewer feedback influenced the revision, and the revised implementation subsequently attracted additional feedback.

### [1012988 — Nova quota checks](https://review.opendev.org/c/openstack/nova/+/1012988)

**4 patch sets · 14 review comments**

This is the same influential outlier we encountered during H1.

- On October 30, a reviewer suggested combining tests to improve execution speed.
- Nine minutes later, patch set 3 was uploaded. The author subsequently confirmed combining the tests.
- On November 2, another reviewer recommended separating the tests so each tested one behavior.
- Approximately 25 minutes later, patch set 4 was uploaded. The author confirmed separating them again.

This is a particularly useful example of repeated feedback producing additional revisions, including conflicting reviewer preferences.

## 5. Multiple revisions with little or no feedback

### [1011833 — OVN health check events](https://review.opendev.org/c/openstack/ovn-octavia-provider/+/1011833)

**7 patch sets · 1 review comment**

The reviewer identified a logical error and supplied a reproducible test case.

The author confirmed incorporating it into patch set 2. Subsequent revisions tell a different story.

| Patch set | Observed explanation |
|---|---|
| 2 | Reviewer feedback |
| 3 | Related change reworked |
| 4–7 | Rebases recorded by Gerrit |

Only one revision can be directly attributed to the recorded reviewer feedback with confidence.

### [1010987 — Cisco trunk configuration](https://review.opendev.org/c/openstack/networking-generic-switch/+/1010987)

**7 patch sets · 1 review comment**

- October 16 — All seven patch sets uploaded.
- October 20 — Change marked ready for review.
- October 28 — First reviewer comment received.

All six subsequent uploads were marked as work in progress. The reviewer eventually asked about switch behavior, and the author responded with test results.

Here, the recorded reviewer comment could not have caused any of the revisions.

### [1012736 — Rally constraints update](https://review.opendev.org/c/openstack/rally-openstack/+/1012736)

**9 patch sets · 0 review comments**

The history contains:

- Failed CI checks on patch sets 3, 4, 5 and 7.
- Two recheck commands.
- Four approval messages containing votes alone.
- Successful checks on patch sets 8 and 9.

The pattern is consistent with CI troubleshooting, although we cannot establish the exact motivation behind every revision.

### [719363 — Rally CI role](https://review.opendev.org/c/openstack/rally-openstack/+/719363)

**11 patch sets · 0 review comments**

Interestingly, all eleven patch sets were uploaded between April 12 and April 14, **2020**. The report was eventually abandoned on November 2, 2026.

The history contains five failed CI checks and two published edits.

This also highlights a limitation of selecting reports by closure date. Some reports represent development activity from years earlier.

## 6. What explains revisions without feedback?

Among the 50 revised reports with zero qualifying review comments, I found the following.

| Recorded activity | Reports |
|---|---:|
| Rebase notices | 14 |
| Commit message updates | 14 |
| Work-in-progress revisions | 10 |
| At least one of these activities | 29 |

These categories overlap. Together, they provide some context for 58% of the revised reports without written feedback.

## 7. Preliminary conclusion

**H2 is supported as an association in this sample, but the direction of causality remains unresolved.**

The evidence suggests a feedback loop.

```text
Initial submission
        ↓
Reviewer feedback
        ↓
Author revises implementation
        ↓
Additional opportunities for review
        ↓
Further feedback and revisions
```

Several other factors can independently increase revision counts, including CI failures, rebases, commit message corrections and ongoing development.

For the full dataset, I recommend retaining the original H2 analysis alongside these additional measures:

- Number of revisions uploaded before the first review.
- Number of revisions following fresh reviewer feedback.
- Number of explicitly recorded rebases and work-in-progress uploads.
- Whether feedback arrived only after the final revision.

The timing analysis already captures these variables. We should also remember that discussions outside Gerrit are unavailable and that a comment preceding a revision does not establish causation.

## 8. Generated files

| File | Purpose |
|---|---|
| [analyze_h2.py](./analyze_h2.py) | Reusable H2 analysis |
| [Correlation results](./data/analysis/first_200/h2/correlation.csv) | Spearman's correlation |
| [Group statistics](./data/analysis/first_200/h2/patch_set_groups.csv) | Patch set comparisons |
| [Timing summary](./data/analysis/first_200/h2/timing_summary.csv) | Aggregate timing results |
| [Report timing](./data/analysis/first_200/h2/report_timing.csv) | Individual report timing variables |
| [Event timeline](./data/analysis/first_200/h2/event_timeline.csv) | All 643 upload, review and author events |
| [Detailed findings](./data/analysis/first_200/h2/findings.md) | Saved analysis and case studies |

All three figures are saved at 300 DPI. All 32 automated tests passed, and I verified the event timestamps against the raw JSON files.

I also extracted the common statistical functions into [review_analysis.py](./review_analysis.py) so H1 and H2 use identical methods. The existing H1 results remain byte-for-byte unchanged.

To rerun H2 on the full dataset:

```bash
.venv/bin/python analyze_h2.py \
  --csv data/analysis/all/analysis_dataset.csv
```

The background download is continuing and had reached **2,043 of 4,202 reports** at the last check.
````

## 253. Prompt

````text
The reverse causality examples are quite interesting, especially the nova one where reviewers had conflicting suggestions

Lets move on to H3 now. Do reports that initially fail CI receive more human review comments afterwards?

Compare the passed and failed groups using post_ci_review_comment_count. Keep the missing CI results separate and exclude them from the statistical comparison

I think a Mann Whitney U test would make sense here. Also calculate an effect size and compare the percentage of reports receiving any feedback after CI in both groups

Generate some suitable visualizations and look into a few actual reports from both groups. I'm particularly interested in whether reviewers are actually discussing the CI failures or if their feedback is completely unrelated

Also consider cases where CI failed because of infrastructure issues rather than problems with the code itself

Keep it consistent with the previous analyses and use the same 200 reports for now
````

## 254. Assistant update

````text
I’ll verify the post-CI counts for the same 200 reports, then compare failed and passed checks with a Mann–Whitney test and an effect size. I’ll also read the Zuul results and reviewer discussions together to distinguish comments about a failure from feedback that simply came later.
````

## 255. Command · completed · exit 0

````text
pwd; git status --short; ls; cat requirements.txt; ls data/analysis/first_200; cat review_analysis.py; tail -1 data/download.log
````

## 256. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
print(d.groupby(ci)[post].describe().to_string())
print(pd.crosstab(ci,p))
print('any after',d.groupby(ci)[post].agg(['sum',lambda v:(v>0).sum()]))
print(d[ci=='FAILED'].sort_values(post,ascending=False).to_string(columns=['change_number','project','status','latest_patch_set_number','ps1_check_result_count','review_comment_count',post,'subject'],index=False,max_colwidth=57))
print(d[(ci=='PASSED')&(p>0)].sort_values(post,ascending=False).to_string(columns=['change_number','project','status',post,'subject'],index=False,max_colwidth=58))
print(check(1013010)['message'][:1100])
print(c.columns)
PY
````

## 257. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
def bad(txt):
 return ', '.join(re.sub(r'https?://\S+','',l[2:]).replace('  : ', '/').split(' in ')[0] for l in txt.splitlines() if l.startswith('- ') and not (' : SUCCESS' in l or ' : SKIPPED' in l or '(non-voting)' in l))
def show3(nums,limit=250,ops=False):
 for n in nums:
    z=dr.loc[n]
    print('\n',n, z.initial_ci_result, z.initial_ci_timestamp_utc[:19],bad(check(n)['message'])[:390])
    rows=after(n)
    for a in rows.itertuples():
       dt=a.timestamp_utc[:16]
       if a.tag=='autogenerated:zuul:check':print(dt,'PS',a.patch_set, a.clean_text[:15],bad(a.raw_text)[:85])
       elif a.decision=='included' or (ops and a.category in ('operational','author','acknowledgement')):
           print(dt, a.patch_set,a.category,' '.join(a.clean_text.split())[:limit])
show3(fail[fail[post]>0].change_number,limit=380,ops=True)
PY
````

## 258. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
def bad(txt):
 return ', '.join(re.sub(r'https?://\S+','',l[2:]).replace('  : ', '/').split(' in ')[0] for l in txt.splitlines() if l.startswith('- ') and not (' : SUCCESS' in l or ' : SKIPPED' in l or '(non-voting)' in l))
def show3(nums,limit=250,ops=False):
 for n in nums:
    z=dr.loc[n]
    print('\n',n, z.initial_ci_result, z.initial_ci_timestamp_utc[:19],bad(check(n)['message'])[:390])
    rows=after(n)
    for a in rows.itertuples():
       dt=a.timestamp_utc[:16]
       if a.tag=='autogenerated:zuul:check':print(dt,'PS',a.patch_set, a.clean_text[:15],bad(a.raw_text)[:85])
       elif a.decision=='included' or (ops and a.category in ('operational','author','acknowledgement')):
           print(dt, a.patch_set,a.category,' '.join(a.clean_text.split())[:limit])

for n in fail.change_number:
 rows=after(n)
 reruns=rows[(rows.patch_set==1)&(rows.tag=='autogenerated:zuul:check')&(rows.author_id.astype(str)=='22348')]
 ops=rows[rows.category=='operational']
 print(n, int(dr.loc[n,post]),'*' if any('Build succeeded' in x for x in reruns.raw_text) else ' ',bad(check(n)['message'])[:110],'+','/'.join(' '.join(a.raw_text.split())[:100] for a in ops.itertuples())[:120])
print('votes',pd.crosstab(ci,p).to_string())
print('MWU')
f=fail[post].to_numpy(); b=passed[post].to_numpy(); print((f[:,None]>b).sum(), (f[:,None]==b).sum(),(f[:,None]<b).sum())
print('diff',11/39-35/126)
print('authors',c[c.tag=='autogenerated:zuul:check'].author_id.value_counts())
print('missing',d.initial_ci_missing_reason.value_counts())
print('1013396')
for a in c[c.change_number==1013396].sort_values('timestamp_utc').itertuples():print(a.category,a.raw_text[:175],a.in_reply_to)
PY
````

## 259. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
for n in passed.loc[passed[post]>0,'change_number']:
 w=after(n)
 print(n,' / '.join(' '.join(m.clean_text.split())[:120] for m in w[w.decision=='included'].itertuples()))
for n in [1013596,1013403,1013010,1008029,1012924,1012988,1013458,1013396]:
 print(n,dr.loc[n,'url'])
 for a in c.loc[c.change_number==n].sort_values("timestamp_utc").itertuples():
  if a.category in ['review','author','operational'] and (n not in [1012988] or a.category=='operational'): print(a.timestamp_utc[:19],a.category,a.file_path, a.line, ' '.join(a.raw_text.split())[:100])
  if a.tag=='autogenerated:zuul:check' and a.patch_set==1: print(a.timestamp_utc[:19],a.clean_text[:20],[l[:160] for l in a.raw_text.splitlines() if 'timeout' in l.lower() or 'TIMED_OUT' in l])
PY
````

## 260. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
def bad(txt):
 return ', '.join(re.sub(r'https?://\S+','',l[2:]).replace('  : ', '/').split(' in ')[0] for l in txt.splitlines() if l.startswith('- ') and not (' : SUCCESS' in l or ' : SKIPPED' in l or '(non-voting)' in l))
def show3(nums,limit=250,ops=False):
 for n in nums:
    z=dr.loc[n]
    print('\n',n, z.initial_ci_result, z.initial_ci_timestamp_utc[:19],bad(check(n)['message'])[:390])
    rows=after(n)
    for a in rows.itertuples():
       dt=a.timestamp_utc[:16]
       if a.tag=='autogenerated:zuul:check':print(dt,'PS',a.patch_set, a.clean_text[:15],bad(a.raw_text)[:85])
       elif a.decision=='included' or (ops and a.category in ('operational','author','acknowledgement')):
           print(dt, a.patch_set,a.category,' '.join(a.clean_text.split())[:limit])
for n in [1013487,1003148,1011510,1013458,1013403,1013596,1012988,1013010,1002553]:
 print(n,dr.loc[n,'url'],dr.loc[n,'initial_ci_timestamp_utc'][:19])
 for a in c[c.change_number==n].sort_values('timestamp_utc').itertuples():
    if a.category=='bot':
      if n in [1013487,1003148,1002553] and ('Build fail' in a.clean_text or n==1013487):
       print(a.timestamp_utc[:19],a.patch_set,a.tag,a.clean_text[:30],bad(a.raw_text)[:110], [l.split()[1] for l in a.raw_text.splitlines() if ('codegenerator' in l and l.startswith('-'))])
    elif a.category in ['review','operational'] and n in [1013487,1011510,1003148]:
      print(a.timestamp_utc[:19],a.patch_set,a.category,a.raw_text[:90])
 print('ps1 negative job results',[re.sub(' https?://[^ ]+','',l) for l in check(n)['message'].splitlines() if l.startswith('- ') and ' : SUCCESS' not in l and ' : SKIPPED' not in l][:7])
w=0;ps1=0;afterpass=0;reports=0; laterfailed=0; notes=[]
for n in fail.change_number:
 a=after(n); passed2=a[(a.tag=='autogenerated:zuul:check')&a.raw_text.str.contains('Build succeeded \\(check pipeline\\)')]
 if len(passed2):
  laterfailed+=1
  ps1+=int(1 in list(passed2.patch_set))
  b=a[(a.decision=='included')&(a.timestamp_utc>passed2.timestamp_utc.min())]
  afterpass+=len(b)
  if len(b):reports+=1;notes.append((n,len(b),int(dr.loc[n,post])))
print('ever recovered, ps1, after recovery, reports:',laterfailed,ps1,afterpass,reports,notes)
print('with links to methods',dr.loc[1003202].url)
PY
````

## 261. Assistant update

````text
The feedback rates are almost identical so far, at 28.2% after a failure and 27.8% after a pass. I found an important timing detail too. Of the 32 comments after an initial failure, 25 came after Zuul had already reported a successful check. I’ll keep those comments in the requested metric and show the timing separately.
````

## 262. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
for n in fail[fail[post]>0].change_number:
 for a in after(n).query('decision=="included"').itertuples():
    print(n,a.record_id,a.patch_set,a.file_path[-22:],len(a.clean_text),a.clean_text[:44].replace('\n',' '))
    if len(a.clean_text)>380:print(a.clean_text[380:950])
print('possible infrastructure')
for n in fail.change_number:
 a=check(n)['message']
 odd=[re.sub('https?://[^ ]+','',l) for l in a.splitlines() if l.startswith('- ') and ' : SUCCESS' not in l and ' : SKIPPED' not in l and 'non-voting' not in l and ' : FAILURE' not in l]
 if odd:print(n,odd[:2])
print('passed with failed nonvoting jobs',sum(any(l.startswith('- ') and ' : SUCCESS' not in l and ' : SKIPPED' not in l and 'non-voting' in l for l in check(n)['message'].splitlines())for n in passed.change_number))
print('sample elapsed hours',(d.review_duration_hours-d.hours_to_initial_ci).groupby(ci).median())
print('pass fail status',pd.crosstab(ci,d.status))
PY
````

## 263. Command · completed · exit 0

````text
cat prepare_dataset.py | head -92; head -74 visualize_comments.py; cat requirements.txt
````

## 264. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
cnt=co.Counter()
for n in d[ci!='MISSING'].change_number:
 for l in check(n)['message'].splitlines():
  if not l.startswith('- '):continue
  if ' : ' not in l:print('unexpected',l[:100]);continue
  cnt[(dr.loc[n,'initial_ci_result'],l.split(" : ")[-1].split()[0],('non-voting' in l))]+=1
print(cnt)
print('AI flagged',c[(c.decision=='included')].ai_assistance_disclosed.value_counts())
print('1013458 and 1013502',c[(c.change_number.isin([1013458,1013502]))&(c.category=='system')].raw_text.str[:165].to_list())
print('Mann Whitney')
x=d[ci!='MISSING'].sort_values('initial_ci_result')[post]
a=39
v=(2*x.rank()-len(x)-1).to_numpy(np.int64)
rng=np.random.default_rng(202611)
extreme=0
for i in range(0,99999,512):
 row=rng.permuted(np.broadcast_to(v,(min(512,99999-i),len(v))),axis=1)
 extreme+=np.count_nonzero(np.abs(row[:,:a].sum(axis=1))>=abs(v[:a].sum()))
print(v[:a].sum(),extreme)
print(c[c.change_number==1013010].query("decision=='included'").clean_text.tolist())
PY
````

## 265. Assistant update

````text
I found both kinds of CI discussion. One reviewer explicitly referred to a failing functional test, while a reviewer on a passed report discussed a failed non-voting job. I’ll preserve the overall Zuul result and record job-level issues separately, including timeouts and successful reruns on the same patch set.
````

## 266. Command · completed · exit 0

````text
cat > analyze_h3.py <<'PY'
"""H3: Compare written feedback after the first completed PS1 Zuul check.

Use the analysis dataset and sibling classified_comments.csv from the same run.
For all reports: python analyze_h3.py --csv data/analysis/all/analysis_dataset.csv
"""

import argparse
import csv
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
import seaborn as sns

from prepare_dataset import BUILD_RESULT, CHECK_TAG, ZUUL_ID, utc
from review_analysis import PERMUTATIONS, SEED, box_plot, group_summary
from visualize_comments import BLUE, GRID, INK, METRIC, TEAL, dataset_label, figure, read_reports


DEFAULT_CSV = Path("data/analysis/first_200/analysis_dataset.csv")
CI = "initial_ci_result"
TIME = "initial_ci_timestamp_utc"
POST = "post_ci_review_comment_count"
GROUPS = ["FAILED", "PASSED"]
JOB = re.compile(r"^- (\S+) .*? : (\w+)", re.M)


def load_data(path):
    reports = read_reports(path)
    required = {"change_number", CI, TIME, POST, "initial_ci_message_id", "initial_ci_missing_reason"}
    if not required.issubset(reports):
        raise ValueError(f"Missing analysis columns: {sorted(required - set(reports))}")
    if not reports[CI].isin(GROUPS + ["MISSING"]).all():
        raise ValueError("Expected FAILED, PASSED or MISSING for every initial check")
    missing = reports[CI] == "MISSING"
    fields = [POST, TIME, "initial_ci_message_id"]
    if reports.loc[missing, fields].notna().any().any() or reports.loc[~missing, fields].isna().any().any():
        raise ValueError("Only reports with missing CI should have blank post-CI fields")
    counts = pd.to_numeric(reports.loc[~missing, POST], errors="coerce")
    if (not np.isfinite(counts).all() or (counts < 0).any() or (counts % 1 != 0).any()
            or (counts > reports.loc[~missing, METRIC]).any()):
        raise ValueError("Invalid post-CI review count")
    valid = reports.loc[~missing].copy()
    valid[POST] = counts.astype(int)
    valid[CI] = pd.Categorical(valid[CI], categories=GROUPS, ordered=True)
    return valid, reports.loc[missing].copy()


def mann_whitney(failed, passed, permutations=PERMUTATIONS, seed=SEED):
    """U for failures, midranks for ties. Shuffle group labels conditional on counts."""
    m, n = len(failed), len(passed)
    if not m or not n:
        raise ValueError("The Mann–Whitney comparison requires both CI groups")
    pooled = pd.Series(np.concatenate([failed, passed]))
    # Summing twice-centered ranks in the failed group gives 2U - mn exactly.
    centered = (2 * pooled.rank(method="average") - (m + n + 1)).to_numpy(dtype=np.int64)
    observed = int(centered[:m].sum())
    rng = np.random.default_rng(seed)
    extreme = 0
    for start in range(0, permutations, 512):
        batch = min(512, permutations - start)
        shuffled = rng.permuted(np.broadcast_to(centered, (batch, m + n)), axis=1)
        extreme += np.count_nonzero(np.abs(shuffled[:, :m].sum(axis=1)) >= abs(observed))
    u = (observed + m * n) / 2
    return dict(failed_n=m, passed_n=n, u_failed=u, u_passed=m * n - u,
                p_two_sided=(extreme + 1) / (permutations + 1),
                rank_biserial_failed_minus_passed=observed / (m * n),
                probability_failed_higher_half_ties=u / (m * n),
                permutations=permutations, seed=seed)


def wilson(k, n):
    """95% Wilson interval for the fraction of reports receiving feedback."""
    z = NormalDist().inv_cdf(0.975)
    center = (k + z*z / 2) / (n + z*z)
    margin = z * math.sqrt(k * (n - k) / n + z*z / 4) / (n + z*z)
    return max(0, center - margin), min(1, center + margin)


def compare(valid):
    failed, passed = [valid.loc[valid[CI] == group, POST].to_numpy() for group in GROUPS]
    stats = mann_whitney(failed, passed)
    summary = group_summary(valid, CI, metric=POST)
    for group, row in summary.iterrows():
        lo, hi = wilson(row.with_feedback, row.reports)
        summary.loc[group, "feedback_percent_low95"] = 100 * lo
        summary.loc[group, "feedback_percent_high95"] = 100 * hi
    # Newcombe's independent-proportions interval, using the Wilson limits.
    f, p = summary.loc["FAILED"], summary.loc["PASSED"]
    gap = f.feedback_percent - p.feedback_percent
    stats.update(
        rate_difference_pp=gap,
        rate_difference_low95_pp=gap - math.hypot(f.feedback_percent - f.feedback_percent_low95,
                                                  p.feedback_percent_high95 - p.feedback_percent),
        rate_difference_high95_pp=gap + math.hypot(f.feedback_percent_high95 - f.feedback_percent,
                                                   p.feedback_percent - p.feedback_percent_low95),
    )
    return summary, stats


def read_history(path):
    """Read relevant timeline records once, retaining both review sources."""
    reviews, checks = defaultdict(list), defaultdict(list)
    csv.field_size_limit(32 * 1024 * 1024)
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            number = int(row["change_number"])
            if row["decision"] == "included":
                reviews[number].append(row)
            if (row["source"] == "message" and row["tag"] == CHECK_TAG
                    and row["author_id"] == str(ZUUL_ID)):
                match = BUILD_RESULT.search(row["raw_text"])
                if match:
                    checks[number].append(dict(
                        time=utc(row["timestamp_utc"]), patch_set=int(row["patch_set"]),
                        result="PASSED" if match[1].lower() == "succeeded" else "FAILED",
                        record_id=row["record_id"], raw=row["raw_text"],
                    ))
    return reviews, checks


def job_issues(raw):
    """Preserve job labels as evidence. A timeout or a rerun cannot diagnose the cause."""
    issues, nonvoting = [], []
    for line in raw.splitlines():
        match = JOB.match(line)
        if match and match[2] not in {"SUCCESS", "SKIPPED"}:
            target = nonvoting if "(non-voting)" in line else issues
            target.append(f"{match[1]} {line.split(' : ', 1)[1].split(' in ', 1)[0]}")
    return " | ".join(issues), " | ".join(nonvoting)


def audit_history(valid, path):
    reviews, checks = read_history(path)
    audit, feedback = [], []
    for report in valid.to_dict("records"):
        number, start = report["change_number"], utc(report[TIME])
        history = sorted(checks[number], key=lambda e: e["time"])
        first = [e for e in history if e["patch_set"] == 1]
        initial = next((e for e in first if e["record_id"] == report["initial_ci_message_id"]), None)
        if (not initial or initial["time"] != start or initial["result"] != report[CI]
                or first[0]["time"] != start
                or any(e["time"] == start and e["result"] != report[CI] for e in first)):
            raise ValueError(f"Initial Zuul result mismatch for {number}")
        later_passes = [e for e in history if e["result"] == "PASSED" and e["time"] > start]
        later = later_passes[0]["time"] if later_passes else None
        issues, nonvoting = job_issues(initial["raw"])
        records = sorted(reviews[number], key=lambda row: row["timestamp_utc"])
        ids = {(r["source"], r["record_id"]) for r in records}
        if len(records) != report[METRIC] or len(ids) != len(records):
            raise ValueError(f"Review count mismatch or duplicate review for {number}")
        times = []
        for row in records:
            time = utc(row["timestamp_utc"])
            if time <= start:
                continue
            times.append(time)
            feedback.append(dict(
                change_number=number, initial_ci_result=report[CI], initial_ci_timestamp_utc=start,
                timestamp_utc=time, patch_set=row["patch_set"], source=row["source"],
                record_id=row["record_id"], file_path=row["file_path"],
                after_later_pass=bool(later is not None and time > later),
                tied_with_later_pass=time == later, text=row["clean_text"],
            ))
        if len(times) != report[POST]:
            raise ValueError(f"Post-CI count mismatch for {number}")
        audit.append(dict(
            change_number=number, project=report.get("project"), url=report.get("url"),
            initial_ci_result=report[CI], initial_ci_timestamp_utc=start,
            initial_ci_message_id=initial["record_id"], initial_job_issues=issues,
            initial_nonvoting_issues=nonvoting, post_ci_review_comment_count=len(times),
            first_post_ci_review_utc=times[0] if times else None,
            first_later_pass_utc=later,
            first_later_pass_patch_set=later_passes[0]["patch_set"] if later_passes else None,
            later_pass_on_ps1=any(e["patch_set"] == 1 for e in later_passes),
            reviews_after_later_pass=sum(t > later for t in times) if later is not None else 0,
            reviews_tied_with_later_pass=times.count(later),
        ))
    return pd.DataFrame(audit), pd.DataFrame(feedback, columns=[
        "change_number", CI, TIME, "timestamp_utc", "patch_set", "source", "record_id",
        "file_path", "after_later_pass", "tied_with_later_pass", "text",
    ])


def rate_plot(summary, label, period, excluded):
    n = summary.reports.sum()
    fig, ax = figure(
        "Reports receiving feedback after CI",
        f"At least one qualifying comment after the first check. {n:,} reports compared, {excluded:,} missing results excluded.",
        label, period,
        "Dots show the percentage of reports with feedback. Lines show 95% Wilson intervals for each group.",
        left=0.18,
    )
    fig.subplots_adjust(right=0.745, top=0.65, bottom=0.245)
    for i, (group, color) in enumerate(zip(GROUPS, [BLUE, TEAL])):
        row = summary.loc[group]
        low, high = row.feedback_percent_low95, row.feedback_percent_high95
        ax.hlines(i, low, high, color=color, linewidth=3)
        ax.vlines([low, high], i - 0.055, i + 0.055, color=color, lw=2)
        ax.scatter(row.feedback_percent, i, color=color, edgecolor="white", linewidth=2, s=175, zorder=3)
        ax.text(1.04, i, f"{row.feedback_percent:.1f}%    ({int(row.with_feedback):,}/{int(row.reports):,})",
                transform=ax.get_yaxis_transform(), va="center", size=13, color=INK, weight="bold")
    ax.set_xlim(0, min(100, 10 * math.ceil((summary.feedback_percent_high95.max() + 2) / 10)))
    ax.set_ylim(1.55, -0.55)
    ax.set_yticks([0, 1], ["Failed", "Passed"], weight="bold")
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
    ax.set_xlabel("Reports with post-CI feedback", labelpad=10, color=INK)
    ax.grid(axis="x", color=GRID)
    return fig


def generate(path, output):
    valid, missing = load_data(path)
    summary, stats = compare(valid)
    audit, feedback = audit_history(valid, path.with_name("classified_comments.csv"))
    count = len(valid) + len(missing)
    label = dataset_label(path, count)
    period = ""
    if "closed_utc" in valid:
        dates = pd.to_datetime(pd.concat([valid.closed_utc, missing.closed_utc]), utc=True)
        period = f"   /   {dates.min():%d %b %Y} – {dates.max():%d %b %Y} UTC".upper()
    output.mkdir(parents=True, exist_ok=True)
    for name, table in [
        ("mann_whitney", pd.DataFrame([stats])), ("ci_groups", summary.reset_index()),
        ("missing_ci", missing), ("ci_history", audit), ("post_ci_reviews", feedback),
    ]:
        table.insert(0, "dataset", label)
        table.to_csv(output / f"{name}.csv", index=False, float_format="%.10g")
    print(summary.to_string())
    print(f"U (failed) = {stats['u_failed']}, p = {stats['p_two_sided']:.5f}, "
          f"rank-biserial = {stats['rank_biserial_failed_minus_passed']:.5f}")
    print(f"Excluded {len(missing)} reports with missing CI.")
    failed = audit[audit[CI] == "FAILED"]
    print(f"{failed.later_pass_on_ps1.sum()} failures later passed on PS1. "
          f"{failed.reviews_after_later_pass.sum()} of {failed[POST].sum()} comments after failure "
          "came after a subsequent passing check on any patch set.")

    sns.set_theme(style="white", font="DejaVu Sans")
    for name, fig in [
        ("feedback_rates", rate_plot(summary, label, period, len(missing))),
        ("post_ci_boxplot", box_plot(valid, summary, label, period, title="Review comments after the first CI result",
                                     unit="", metric=POST, xlabel="Post-CI review comments per report")),
    ]:
        fig.savefig(output / f"{name}.png", dpi=300, facecolor="white")
        plt.close(fig)
    print(f"Saved H3 results in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Input analysis_dataset.csv")
    parser.add_argument("--output-dir", type=Path, help="Default: h3/ beside the analysis dataset")
    args = parser.parse_args()
    try:
        generate(args.csv, args.output_dir or args.csv.parent / "h3")
    except (OSError, ValueError, csv.Error, KeyError) as error:
        parser.exit(1, f"H3 analysis stopped: {error}\n")
PY
````

## 267. File edit · completed

````text
update $PROJECT/review_analysis.py
````

## 268. Command · completed · exit 0

````text
.venv/bin/python analyze_h3.py; cat data/analysis/first_200/h3/mann_whitney.csv; git status --short
````

## 269. Assistant update

````text
The Mann–Whitney test found no clear difference in post-CI comment counts. The rank-biserial effect size is −0.013, very close to zero. I’m checking all 32 comments in the failed group individually, including whether each one refers to the original failure, a later CI problem, or something else.
````

## 270. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h3/feedback_rates.png --out /tmp/h3_check_feedback_rates.png
````

## 271. Image inspected

````text
file:///tmp/h3_check_feedback_rates.png
````

## 272. Command · completed · exit 0

````text
sips -Z 1100 data/analysis/first_200/h3/post_ci_boxplot.png --out /tmp/h3_check_post_ci_boxplot.png
````

## 273. Image inspected

````text
file:///tmp/h3_check_post_ci_boxplot.png
````

## 274. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
h=pd.read_csv(base/'h3/ci_history.csv')
print(h.groupby('initial_ci_result').initial_nonvoting_issues.count())
print(h.groupby('initial_ci_result').reviews_tied_with_later_pass.sum())
print(h[h.initial_ci_result=='FAILED'].groupby('later_pass_on_ps1')[post].agg(['size','sum',lambda x:sum(x>0)]))
print(h[(h.initial_ci_result=='FAILED')&(h.post_ci_review_comment_count>0)].to_string(columns=['change_number','initial_ci_timestamp_utc','first_later_pass_utc','first_post_ci_review_utc','initial_job_issues'],index=False,max_colwidth=76))
print(c[(c.change_number==1002553)&(c.record_id=='5b1e370b_4f7b207a')].clean_text.iloc[0][-540:])
print(c[(c.change_number==1013396)&(c.category=='system')].raw_text.to_list())
PY
````

## 275. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
print('timing of comments on failed without later pass')
for n in [1012946,1013458,1013396,1013502,1013010,1013596,1013403]:
 print(n,dr.loc[n,'url'],dr.loc[n,'subject'])
 for a in after(n).itertuples():
  if a.category in ['review','author','operational','system']: print(a.timestamp_utc[:16],a.category,a.file_path,str(a.raw_text).replace('\n',' ')[:170])
print('thoughts passed')
for n in [1011510,1013487,1003148]:
 for a in after(n).query('decision=="included"').itertuples():print(n,a.record_id,a.clean_text[:135])
print(pd.crosstab(d.initial_ci_result,d.status))
print(q[q.ai_assistance_disclosed==True].change_number.value_counts())
PY
````

## 276. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
reviews=pd.read_csv(base/'h3/post_ci_reviews.csv',keep_default_na=False)
chosen=reviews[(reviews.initial_ci_result=='FAILED')|reviews.change_number.isin([1011510,1013487,1003148])].copy()
notes={}
def mark(n, label, reason, ids=None):
 rows=chosen[chosen.change_number==n]
 if ids is not None: rows=rows[rows.record_id.isin(ids.split())]
 assert len(rows)>0
 for row in rows.itertuples():
    assert (n,row.record_id) not in notes
    notes[n,row.record_id]=(label,reason)
mark(1012946,"unclear","Suggests narrowing the failover changes and using hostname -s. The job summary alone cannot connect those edits to the OVN failure.")
mark(1003202,"no_visible_link","Schema validation across microversions and downstream changes. PS2 had passed a month earlier.")
mark(1013010,"likely_initial_failure","The .zuul.yaml comment raises IPv6 handling 48 minutes after the IPv6-only job failed. The reviewer does not explicitly cite the job.","47fc9ca1_d32e0964")
mark(1013010,"unclear","Suggests a URI configuration change at the same time. No explicit link between the configuration suggestion and the failed job.","55867a78_1765764c")
mark(1013458,"shared_tooling","Links a companion change. The author discusses a global tox pin, but the record does not establish the cause of both initial failures.")
mark(1012129,"no_visible_link","Question about two test cases in the commit message after PS3 passed. The author describes manual checks without referencing the failed Python job.")
mark(1008029,"explicit_initial_failure","Reviewer explicitly cites the CI failure on the OVS functional test and proposes an attribute fix. The author explains why test discovery was the issue.","49c2e459_90065e9f")
mark(1008029,"no_visible_link","Brief assessment of the revised patch after the next passing check. No explicit CI reference.","1f28aedb_0fad745c")
mark(1013396,"unclear","Brief pointer on .gitignore. The abandonment message mentions instructions in the file, but the comment itself gives little context.")
mark(1012924,"no_visible_link","Reviews API behavior and suitability for backport after the same patch set passed again. No reference to the earlier coverage timeout.")
mark(1002553,"no_visible_link","Reviews naming, call paths or the change as a whole after the PS1 recheck passed. No reference to the initial threading timeout.","5d23f72a_72fa24a4 aefe45f7_5c930980 22f03eda_4b356aa4 29328327_89de9ca1 30348f92_4f79b97b")
mark(1002553,"later_ci_issue","Describes the Nov 2 SDK gate tox error, distinct from the Aug 26 PS1 threading check timeout.","5b1e370b_4f7b207a")
mark(1012988,"no_visible_link","PS2 passed before the discussion. Reviewers coordinate related patches, clarify the change description, discuss quota behavior and debate test structure. None cites the PS1 failures.")
mark(1013502,"unclear","Mentions parallel work in a tox pinning change without identifying the cause of the failed Swift job.")
mark(1011510,"no_visible_link","Suggestions about names, test doubles and asserting that a service check is called.")
mark(1013487,"initial_nonvoting_job","Explicitly mentions codegenerator and tox. The check passed overall despite a retry limit on the non-voting codegenerator job.")
mark(1003148,"no_visible_link","API filters and deletion error handling on PS7.","7549cc66_e0a319f4 87e4b419_df454101")
mark(1003148,"later_ci_issue","Links a possible CI fix after repeated failures on PS8. The exact job is unspecified.","dc31468e_a3b55b6d")
assert len(chosen)==len(notes)==41
chosen['manual_label'],chosen['reason']=zip(*(notes[row.change_number,row.record_id] for row in chosen.itertuples()))
chosen['url']=chosen.change_number.map(dr.url)
chosen.to_csv(base/'h3/discussion_review.csv',index=False)
print(chosen.groupby(['initial_ci_result','manual_label']).size())

PY
````

## 277. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
from math import comb
values=co.Counter(int(v) for v in p.dropna())
m,n=len(fail),len(passed)
wins=sum(x>y for x in list(fail[post]) for y in list(passed[post]))
equal=sum(x==y for x in list(fail[post]) for y in list(passed[post]))
u=wins+equal/2
target=abs(2*u-m*n)
print('pairwise U and rb',u, (wins-(m*n-equal-wins))/(m*n))
# Counts of allocations of tied ranks conditional on the observed pool.
dp={(0,0):1}
offset=0
for value,count in sorted(values.items()):
 score=2*offset+count-(m+n)
 new=co.Counter()
 for (num,s0),ways in dp.items():
  for k in range(min(count,m-num)+1):
   new[num+k,s0+k*score]+=ways*comb(count,k)
 dp=new
 offset+=count
assert sum(v for (num,s0),v in dp.items() if num==m)==comb(m+n,m)
print('independent conditional enumeration',sum(v for (num,s0),v in dp.items() if num==m and abs(s0)>=target)/comb(m+n,m))
print('feedback rates',11/39,35/126, 'sensitivity failed outlier mean',18/38)
print('status',pd.crosstab(ci,d.status))

PY
````

## 278. Command · completed · exit 0

````text
cat > test_analyze_h3.py <<'PY'
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from analyze_h3 import (
    CI, METRIC, POST, TIME, audit_history, job_issues, load_data, mann_whitney, wilson,
)
from prepare_dataset import CHECK_TAG, ZUUL_ID


class MannWhitneyTests(unittest.TestCase):
    def test_midrank_u_and_effect_agree_with_direct_pairs(self):
        failed, passed = [0, 0, 2], [0, 1, 1, 3]
        pairs = [(x > y) - (x < y) for x in failed for y in passed]
        result = mann_whitney(failed, passed, 999)
        self.assertEqual(result["u_failed"], pairs.count(1) + pairs.count(0) / 2)
        self.assertEqual(result["u_failed"] + result["u_passed"], len(pairs))
        self.assertEqual(result["rank_biserial_failed_minus_passed"], sum(pairs) / len(pairs))
        self.assertEqual(result, mann_whitney(failed, passed, 999))

    def test_direction_and_two_sided_extremes(self):
        for a, b, effect in [([3], [1], 1), ([1], [3], -1), ([0, 0], [0, 0, 0], 0)]:
            result = mann_whitney(a, b, 99)
            self.assertEqual(result["rank_biserial_failed_minus_passed"], effect)
            self.assertEqual(result["p_two_sided"], 1)
        with self.assertRaises(ValueError):
            mann_whitney([], [0])

    def test_wilson_limits(self):
        self.assertAlmostEqual(wilson(0, 10)[0], 0)
        self.assertAlmostEqual(wilson(10, 10)[1], 1)
        lo, hi = wilson(5, 10)
        self.assertAlmostEqual(lo, 0.23659, places=5)
        self.assertAlmostEqual(hi, 1 - lo)


class CIHistoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "analysis_dataset.csv"
        self.rows = pd.DataFrame({
            "change_number": [1, 2, 3], METRIC: [4, 1, 3],
            CI: ["FAILED", "PASSED", "MISSING"], POST: [2, 0, None],
            TIME: ["2026-11-01 01:00:00", "2026-11-01 02:00:00", None],
            "initial_ci_message_id": ["fail", "pass", None],
            "initial_ci_missing_reason": [None, None, "no_zuul_check"],
        })
        self.rows.to_csv(self.path, index=False)

    def test_missing_is_separate_from_zero(self):
        valid, missing = load_data(self.path)
        self.assertEqual(valid[POST].tolist(), [2, 0])
        self.assertEqual(missing.change_number.tolist(), [3])
        self.assertTrue(missing[POST].isna().all())
        for i, value in [(2, 0), (0, None), (0, 1.5), (0, -1), (0, 5)]:
            with self.subTest(row=i, value=value):
                bad = self.rows.copy()
                bad.loc[i, POST] = value
                bad.to_csv(self.path, index=False)
                with self.assertRaises(ValueError):
                    load_data(self.path)

    def test_nonvoting_failures_and_setup_timeout(self):
        raw = ("- test https://example.org : SUCCESS in 2m\n"
               "- docs https://example.org : FAILURE in 1m (non-voting)\n"
               "- unit https://example.org : RETRY_LIMIT Ansible setup timeout in 3m")
        self.assertEqual(job_issues(raw), ("unit RETRY_LIMIT Ansible setup timeout", "docs FAILURE"))

    def test_post_ci_time_both_sources_and_subsequent_success(self):
        valid, _ = load_data(self.path)
        valid = valid.iloc[:1].copy()
        path = self.path.with_name("classified_comments.csv")
        rows = []

        def add(record, when, body="", tag="", author=ZUUL_ID, ps=1, source="message"):
            rows.append(dict(change_number=1, source=source, tag=tag, author_id=author,
                             patch_set=ps, decision="excluded" if body else "included",
                             raw_text=body, record_id=record, clean_text="", file_path="",
                             timestamp_utc="2026-11-01 " + when))

        success = "Build succeeded (check pipeline)."
        add("late", "03:30:00", source="comment", ps=2)
        add("fail", "01:00:00", "Build failed (check pipeline).", CHECK_TAG)
        add("gate", "01:00:01", success, "autogenerated:zuul:gate")
        add("other", "01:00:02", success, CHECK_TAG, author=123)
        add("early", "00:50:00")
        add("equal", "01:00:00")
        add("post", "01:00:03")
        add("rerun", "03:00:00", success, CHECK_TAG)
        pd.DataFrame(rows).to_csv(path, index=False)
        audit, records = audit_history(valid, path)
        self.assertEqual(records.record_id.tolist(), ["post", "late"])
        self.assertEqual(records.after_later_pass.tolist(), [False, True])
        self.assertTrue(audit.later_pass_on_ps1.iloc[0])
        self.assertEqual(audit.reviews_after_later_pass.iloc[0], 1)
        valid[POST] = 3
        with self.assertRaisesRegex(ValueError, "Post-CI count mismatch"):
            audit_history(valid, path)


if __name__ == "__main__":
    unittest.main()
PY
.venv/bin/python -m unittest -q; git diff --check; tail -1 data/download.log
````

## 279. Assistant update

````text
I found one comment that explicitly discussed the initial failure and one likely match. Twenty-four had no visible connection to that failure, and I’ve recorded the reasons and uncertainties for the rest. An independent calculation confirmed the test result, and all 38 tests pass.
````

## 280. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
e=pd.read_csv(base/"h3/ci_history.csv")
rr=pd.read_csv(base/"h3/post_ci_reviews.csv")
tested=0
assert set(pd.read_csv(base/"h3/missing_ci.csv").change_number)==set(d[ci=='MISSING'].change_number)
assert len(e)==e.change_number.nunique()==165
assert len(rr)==127
for row in e.itertuples():
 n=row.change_number
 raw=json.loads(Path(f'data/{n}.json').read_text())
 messages=raw['detail']['messages']
 dated={(m['id'],'message'):m['date'] for m in messages}
 dated.update({(m['id'],'comment'):m['updated'] for records in raw['comments'].values() for m in records})
 checks=sorted((m['date'],m['_revision_number'],m['id'],'FAILED' if 'Build failed (check pipeline).' in m['message'] else 'PASSED') for m in messages if m.get('author',{}).get('username')=='zuul' and m.get('tag')=='autogenerated:zuul:check' and ('Build failed (check pipeline).' in m['message'] or 'Build succeeded (check pipeline).' in m['message']))
 first=next(item for item in checks if item[1]==1)
 assert row.initial_ci_message_id==first[2] and row.initial_ci_result==first[3]
 good=[a for a in checks if a[0]>first[0] and a[3]=='PASSED']
 assert any(a[1]==1 for a in good)==row.later_pass_on_ps1
 eligible={(a.record_id,a.source) for a in q[q.change_number==n].itertuples() if dated[a.record_id,a.source]>first[0]}
 assert eligible=={(a.record_id,a.source) for a in rr[rr.change_number==n].itertuples()}
 assert len(eligible)==row.post_ci_review_comment_count==dr.loc[n,post]
 assert sum(int(bool(good) and dated[i]>good[0][0]) for i in eligible)==row.reviews_after_later_pass
 tested+=1
print('checked all initial jobs, count, times, later checks, source ids',tested)
print(rr.groupby(['initial_ci_result','source']).size())
print(e[e.initial_ci_result=='FAILED'].groupby(e.first_later_pass_utc.isna())[[post,"reviews_after_later_pass"]].agg(['sum','size']))
print(d.loc[d.change_number.isin([1008029,1013010,1012988,1013596,1013403,1012924,1013487,1003148,1011510,1002553]),['change_number','url']].to_string(index=False))
PY
````

## 281. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import analyze_h1,analyze_h2
import tempfile, io, contextlib
for h in (analyze_h1,analyze_h2):
    with tempfile.TemporaryDirectory() as tmp:
        with contextlib.redirect_stdout(io.StringIO()): h.generate(h.DEFAULT_CSV, Path(tmp))
        old=h.DEFAULT_CSV.parent/h.__name__[-2:]
        print(old,[(x.name, x.read_bytes()==(old/x.name).read_bytes()) for x in Path(tmp).iterdir()])
PY
git status --short
````

## 282. File edit · completed

````text
add $PROJECT/data/analysis/first_200/h3/findings.md
````

## 283. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
base=Path("data/analysis/first_200")
d=pd.read_csv(base/"analysis_dataset.csv")
s=d.total_lines_changed
r=d.review_comment_count
c=pd.read_csv(base/"classified_comments.csv",keep_default_na=False)
import json, collections as co,re
changes={n:json.loads(Path(f"data/{n}.json").read_text())["detail"] for n in d.change_number}
ps=d.latest_patch_set_number
group=pd.cut(ps,[0,1,2,4,float('inf')],labels=['1','2','3–4','5+'])
q=c[c.decision=='included']

ci=d.initial_ci_result
post='post_ci_review_comment_count'
p=d[post]
fail=d[ci=='FAILED']
passed=d[ci=='PASSED']
dr=d.set_index("change_number")
def check(n):
 return next(m for m in changes[n]['messages'] if m["id"]==dr.loc[n,'initial_ci_message_id'])
def after(n):
 rows=c[c.change_number==n].sort_values('timestamp_utc',kind='stable')
 return rows[rows.timestamp_utc>dr.loc[n,'initial_ci_timestamp_utc']]
from PIL import Image
path=base/'h3'
for ref in re.findall(r'\]\(([^)]+)\)',(path/'findings.md').read_text()):
 if ref.startswith('https:'): assert ref in set(d.url),ref
 else: assert (path/ref).is_file(),ref
for f in path.glob('*.png'):
 with Image.open(f) as im:
  print(f.name, im.size, im.info['dpi'])
  im.verify()
h=pd.read_csv(path/'ci_history.csv')
a=pd.read_csv(path/'discussion_review.csv')
b=pd.read_csv(path/'post_ci_reviews.csv')
assert len(a[a.initial_ci_result=='FAILED'])==32
assert len(a.merge(b,on=['change_number','record_id','text'],validate='one_to_one'))==41
print(a.groupby('initial_ci_result').change_number.nunique())
print(h[h.initial_ci_result=='FAILED'].first_later_pass_utc.count())
print(len(h),len(b))
print((d.review_duration_hours-d.hours_to_initial_ci).groupby(ci).median())
print("Links and comment IDs verified")
PY
````

## 284. Command · completed · exit 0

````text
ls -l data/analysis/first_200/h3; git status --short; git diff --check; tail -1 data/download.log
````

## 285. Assistant reply

````text
# H3 — Do reports that initially fail CI receive more review comments afterwards?

**The sample provides little evidence supporting H3.** Reports that initially failed CI received almost the same amount of subsequent reviewer feedback as those that passed.

The discussion analysis also revealed that most comments following a failure had no visible connection to the original failure.

## 1. Group comparison

I used `post_ci_review_comment_count`, counting only qualifying review comments posted strictly after the first completed Zuul check on patch set 1.

The 35 reports with missing CI results were excluded from the statistical comparison and saved separately.

| Metric | Failed CI | Passed CI |
|---|---:|---:|
| Reports | 39 | 126 |
| Total post-CI comments | 32 | 95 |
| Mean | 0.821 | 0.754 |
| Median | 0 | 0 |
| First quartile | 0 | 0 |
| Third quartile | 1 | 1 |
| Maximum | 14 | 8 |
| Reports receiving feedback | 11 | 35 |
| **Percentage receiving feedback** | **28.21%** | **27.78%** |

The difference in feedback rates is only **0.43 percentage points**.

## 2. Mann–Whitney U test

I used a two-sided Mann–Whitney U test with average ranks for tied observations and 99,999 permutations, consistent with our previous analyses.

| Statistic | Result |
|---|---:|
| Sample size | 165 |
| Mann–Whitney U | 2,425.5 |
| p-value | 0.8813 |
| Rank-biserial correlation | −0.0128 |
| Effect size interpretation | Negligible |
| Statistically significant at α = 0.05 | No |

The rank-biserial correlation measures the direction and magnitude of the difference between groups. Positive values would indicate more comments among initially failing reports.

Here, the effect is extremely close to zero.

The higher mean in the failed group is largely influenced by a single report receiving 14 comments. Removing that observation would reduce its mean from 0.82 to 0.47. I've retained it in the analysis.

## 3. Visualizations

### Distribution of post-CI review comments

![Post-CI comment distributions](./data/analysis/first_200/h3/post_ci_boxplot.png)

Both groups have identical medians and interquartile ranges.

### Percentage of reports receiving feedback

![Feedback rates with confidence intervals](./data/analysis/first_200/h3/feedback_rates.png)

The lines represent 95% Wilson confidence intervals.

| Initial CI | Feedback rate | 95% confidence interval |
|---|---:|---:|
| Failed | 28.21% | 16.54%–43.78% |
| Passed | 27.78% | 20.70%–36.17% |

The confidence interval for the difference between groups is approximately −13.94 to +17.53 percentage points. The sample is still too small to conclude that the groups are equivalent.

## 4. Are reviewers actually discussing CI failures?

This turned out to be particularly interesting.

I manually examined **all 32 qualifying post-CI comments across the 11 initially failing reports that received feedback**.

| Relationship to initial CI failure | Comments |
|---|---:|
| Explicitly discusses the initial failure | 1 |
| Likely discusses the initial failure | 1 |
| Discusses shared CI tooling issues | 1 |
| Discusses a later CI failure | 1 |
| No visible connection to initial failure | 24 |
| Uncertain | 4 |
| **Total** | **32** |

These classifications are manual judgments based on the discussions and recorded job results. I've saved the reasoning for every comment in the [discussion review CSV](./data/analysis/first_200/h3/discussion_review.csv).

Another important finding emerged from the timestamps.

| Subsequent CI history | Reports |
|---|---:|
| Initially failed | 39 |
| Eventually passed a check | 29 |
| Passed again on the same patch set | 14 |

**25 of the 32 comments (78.1%) were posted after a subsequent successful CI check.**

Consequently, our current metric captures considerable discussion taking place after the initial failure has already been resolved.

## 5. Case studies — Initial CI failures

### [1008029 — Remove use of testscenarios](https://review.opendev.org/c/openstack/os-vif/+/1008029)

**Initial CI failed · 2 subsequent review comments**

| Timestamp (UTC) | Event |
|---|---|
| Sep 30, 11:06 | OVS functional test failed |
| Sep 30, 16:19 | Reviewer suggests a possible fix based on the CI failure |
| Sep 30, 16:53 | Author explains why the test should not have executed |
| Sep 30, 17:02 | Author describes the revised implementation |
| Sep 30, 18:28 | Patch set 2 passes CI |

The reviewer explicitly referenced the CI failure when suggesting an attribute initialization change.

The author investigated further and identified a test discovery problem.

**Interpretation:** This is our strongest example of a CI failure contributing to substantive reviewer discussion.

### [1013010 — Stop relying on external websites in tests](https://review.opendev.org/c/openstack/mistral-tempest-plugin/+/1013010)

**Initial CI failed · 2 subsequent review comments**

The failed job was:

```text
mistral-devstack-tempest-ipv6-only
```

Approximately 48 minutes later, a reviewer commented:

> I guess this requires additional handling for IPv6.

Patch set 2 subsequently passed.

The connection is plausible, although the reviewer did not explicitly reference the failed job.

### [1012988 — Nova quota checks](https://review.opendev.org/c/openstack/nova/+/1012988)

**Initial CI failed · 14 subsequent review comments**

This is the same report we encountered in both H1 and H2.

| Timestamp (UTC) | Event |
|---|---|
| Oct 30, 02:52 | Patch set 1 fails CI |
| Oct 30, 12:02 | Patch set 2 uploaded |
| Oct 30, 13:59 | Patch set 2 passes CI |
| Oct 30, 16:06 | First reviewer comment |

The subsequent discussion focused on related changes, quota handling, test organization and conflicting suggestions about combining tests.

None of the 14 comments explicitly addressed the initial failure.

Yet this single report contributes **43.75% of all post-CI comments in the failed group**.

## 6. Infrastructure-related failures

### [1013596 — OpenDev system configuration](https://review.opendev.org/c/opendev/system-config/+/1013596)

**Initial CI failed · 0 review comments**

| Timestamp (UTC) | Event |
|---|---|
| Nov 2, 19:49 | Base job fails |
| Nov 2, 19:50 | Recheck requested |
| Nov 2, 21:17 | Same patch set passes |

The recheck message stated:

> recheck base job failed talking to the focal node

This is strong evidence of an infrastructure-related problem. Our existing classifier correctly excluded the operational recheck command.

### [1012924 — Fix volume attachment pagination](https://review.opendev.org/c/openstack/nova/+/1012924)

**Initial CI failed · 1 subsequent review comment**

The initial result contained:

```text
openstack-tox-cover : TIMED_OUT
```

A recheck subsequently passed without a new patch set. The reviewer discussed API behavior and backport suitability.

### [1013403 — Swift metadata fix](https://review.opendev.org/c/openstack/swift/+/1013403)

**Initial CI failed · 0 review comments**

One job explicitly reported:

```text
swift-tox-py39 : RETRY_LIMIT Ansible setup timeout
```

Another job also failed, so we cannot confidently attribute the entire CI failure to infrastructure.

Overall, 14 of the 39 initially failing reports subsequently passed on the same patch set. This makes them useful candidates for investigating transient failures, although successful reruns alone cannot establish their root cause.

## 7. Case studies — Initial CI passes

### [1011510 — Masakari dashboard](https://review.opendev.org/c/openstack/masakari-dashboard/+/1011510)

**Initial CI passed · 5 subsequent review comments**

Reviewers requested clearer variable names, more explicit mock names and additional test assertions.

For example:

> Can we assert the call of is_service_enabled ?

The automated checks passed, while human reviewers identified maintainability and testing improvements.

### [1013487 — Manila release notes](https://review.opendev.org/c/openstack/manila/+/1013487)

**Initial CI passed · 1 subsequent review comment**

Despite the overall successful result, a non-voting codegenerator job reached its retry limit.

The reviewer commented:

> the codegenerator job failure would be addressed now because the latest release of tox was constrained.

This illustrates another limitation of our binary CI variable. A successful check can still contain failed individual jobs.

I found **21 of the 126 passing reports** had at least one recorded non-voting job issue.

## 8. Preliminary conclusion

| Hypothesis | Preliminary result |
|---|---|
| H1 — Larger changes receive more comments | Weak positive association |
| H2 — More patch sets correspond to more comments | Moderate positive association |
| H3 — Initial CI failure leads to more subsequent comments | No statistically significant difference |

For H3, I recommend retaining our original metric for the full dataset while conducting additional sensitivity analyses that distinguish:

- Comments received before the first subsequent successful check.
- Comments explicitly discussing CI failures.
- Failures resolved by rechecking the same patch set.
- Failures potentially caused by infrastructure or shared tooling.

Another limitation is that the failed group contains proportionally more abandoned reports. Review duration, project-specific practices and abandonment could all influence the observed relationship.

## 9. Generated files

| File | Purpose |
|---|---|
| [analyze_h3.py](./analyze_h3.py) | Reusable H3 analysis script |
| [Mann–Whitney results](./data/analysis/first_200/h3/mann_whitney.csv) | Test statistics and effect size |
| [Group statistics](./data/analysis/first_200/h3/ci_groups.csv) | Descriptive statistics and confidence intervals |
| [Missing CI reports](./data/analysis/first_200/h3/missing_ci.csv) | All 35 excluded reports |
| [CI history](./data/analysis/first_200/h3/ci_history.csv) | Job issues and subsequent successful checks |
| [Post-CI reviews](./data/analysis/first_200/h3/post_ci_reviews.csv) | All 127 qualifying comments |
| [Manual discussion audit](./data/analysis/first_200/h3/discussion_review.csv) | Individual judgments and reasoning |
| [Detailed findings](./data/analysis/first_200/h3/findings.md) | Saved analysis and case studies |

Both figures are saved at 300 DPI. All 38 automated tests passed, and the previous H1 and H2 outputs remain unchanged.

The full-dataset analysis can be generated with:

```bash
.venv/bin/python analyze_h3.py \
  --csv data/analysis/all/analysis_dataset.csv
```

The numerical analysis is reusable. The manual discussion audit remains specific to this sample.

The background download is continuing and had reached **2,540 of 4,202 reports** at the last check.
````

## 286. Prompt

````text
Interesting that most of the comments after a CI failure actually came after a subsequent successful check. Definitely something worth mentioning in the report later

Since we've already downloaded quite a few more reports lets validate our classification rules on some unseen data

Randomly select 100 reports from the ones already downloaded excluding the first 200. Use a fixed random seed so we can reproduce the sample

Go through the raw discussions and independently identify which comments should count as reviewer feedback before comparing them with our classifier's output

I want to see the false positives, false negatives, precision, recall and F1 score. Also check if there are any previously unidentified bots or recurring patterns we missed

Don't change the classification rules yet. Lets see how well the current implementation performs first and keep these validation results separate from our earlier analysis
````

## 287. Assistant update

````text
I’ll freeze the eligible download list, draw 100 reports with a fixed seed, and review their raw discussions before running the classifier on them. I’ll save the manual decisions and the comparison separately from the first 200 reports, without changing the rules.
````

## 288. Command · completed · exit 0

````text
pwd; ls -la; git status --short; ls data/analysis; head -2 data/closed_changes_2026_11.csv; head -1 data/analysis/first_200/analysis_dataset.csv; tail -2 data/download.log; ls data/*.json | wc -l; cat .gitignore
````

## 289. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base.mkdir(parents=True,exist_ok=False)
seed=202611
manifest=read(Path("data/closed_changes_2026_11.csv"))
exclude=[r["change_number"] for r in read(Path("data/analysis/first_200/analysis_dataset.csv"))]
assert len(set(exclude))==200 and [r['change_number'] for r in manifest[:200]]==exclude
ready={p.stem:p for p in Path('data').glob('*.json') if p.stem.isdecimal()}
frozen=datetime.datetime.now(datetime.timezone.utc).isoformat()
pool=[]; invalid=[]
for row in manifest[200:]:
 n=row['change_number']
 if n not in ready:continue
 try:
  raw=json.loads(ready[n].read_text())
  assert str(raw['detail']['_number'])==n and isinstance(raw['detail']['messages'],list) and isinstance(raw['comments'],dict)
 except Exception:
  invalid.append(n);continue
 pool.append(row)
assert len(set(a['change_number'] for a in pool))==len(pool)
sample=random.Random(seed).sample(pool,100)
save(base/'eligible.csv',pool)
save(base/'sample.csv',sample)
meta={'snapshot_utc':frozen,'seed':seed,'method':'random.Random(seed).sample(eligible_rows, 100), in frozen eligible.csv order','python':sys.version.split()[0],'downloaded_json':len(ready),'manifest_records':len(manifest),'excluded_first':len(exclude),'invalid_json':invalid,'eligible':len(pool),'sample_size':len(sample),'eligible_sha256':digest(base/'eligible.csv'),'sample_sha256':digest(base/'sample.csv'),'raw_sha256':{a['change_number']:digest(ready[a['change_number']]) for a in sample},'classifier_sha256':digest(Path("classify_comments.py"))}
(base/'snapshot.json').write_text(json.dumps(meta,indent=2)+'\n')
print({k:v for k,v in meta.items() if 'sha256' not in k})
print('Sample',Counter(a['status'] for a in sample),len(set(a['project'] for a in sample)),min(a['closed_utc'] for a in sample),max(a['closed_utc'] for a in sample))
PY
````

## 290. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
save(base/'raw_records.csv',events)
print('records',len(events),Counter(e["source"] for e in events))
print(Counter((e['source'],e['tag']) for e in events))
print('owners',sum(e['owner_id']==e['author_id'] for e in events))
aa=Counter((e['author_id'],e['username'],e['author_name'],e['author_tags']) for e in events)
for a,k in aa.most_common():
 if k>=4 or a[-1] or any(x in str(a).lower() for x in ['bot','service','ci ','jenkins','zuul','spren','auto','robot']):print(k,*a)
print('no authors',sum(not e['author_id'] for e in events))
print('subjects')
for i,r in enumerate(sample): print(i+1,r['change_number'],r['project'].split('/')[-1],r['subject'][:60])
PY
````

## 291. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
by=defaultdict(list)
for e in events:
 if e["owner_id"]!=e["author_id"] and (not e['tag'].startswith("autogenerated:") or e['author_id'] not in (22348,)):by[e['author_id']].append(e)
for id_,items in sorted(by.items(),key=lambda v:-len(v[1])):
 a=items[0]; print(id_,len(items),a['author_name'][:22],a['username'] if len(items)<5 else '', '|', ' '.join(a['text'].split())[:64])
print('gerrit system exceptions')
ns=[a for a in events if a['tag'].startswith('autogenerated:gerrit:')]
for tag in sorted(set(a['tag'] for a in ns)):
 xs=[a for a in ns if a['tag']==tag];print(tag,len(xs),max(len(a['text']) for a in xs),len([a for a in xs if a['owner_id']!=a['author_id']]))
for a in ns:
 if a['owner_id']!=a['author_id'] and ('\n\n' in a['text']) and 'Outdated Votes:' not in a['text']:print(a['record_no'],a['text'][:175])

PY
````

## 292. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
for aid in [38903,38816,39212,38330,35822,39082,38702,39323,38914,38833,39087,39391,29122,34420,37025]:
 xs=[e for e in events if e['author_id']==aid]; print(aid,xs[0]['author_name'],Counter((e['tag'],e['source'],e['author_id']==e['owner_id']) for e in xs))
 for e in ([a for a in xs if a['source']=='comment'] or xs)[:2]:print(e['record_no'],e['change_number'],' '.join(e['text'].split())[:250])
print('custom tags')
for a in events:
 if a['tag'] and not a['tag'].startswith('autogenerated:') and a['tag']!='mnasim-review-replies':print(a['record_no'],a['author_name'],a['change_number'],a['text'][:165])
PY
````

## 293. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
print('Archon')
print(Counter(" ".join(a['text'].split())[:95] for a in events if a['author_id']==38903 and a['source']=='message'))
print('potential ownership')
for v in [39212,38903,28715,38059,39225]:
 for n in set(a['change_number'] for a in events if a['author_id']==v):
  doc=docs[n]['detail']; print(v,n,doc['owner'].get('name'),Counter(a['author_id'] for a in events if a['change_number']==n and a['tag'].endswith(('newPatchSet','newWipPatchSet'))))
print("archon refs")
for a in events:
 if re.search('archon|spren|sword nimi|automated review|coding agent',a['text'],re.I) and a['tag']!='autogenerated:zuul:check':print(a['record_no'], a['author_name'],re.search(r'.{0,40}(?:archon|spren|sword nimi|automated review|coding agent).{0,75}',a['text'],re.I).group())

PY
````

## 294. Web lookup

````text
"Archon Spren" automated review OpenDev bot AI Monty Taylor wandertracks ...
````

## 295. Web lookup

````text
"Archon Spren" automated review OpenDev bot AI Monty Taylor wandertracks ...
````

## 296. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
for n in ['1015259','1015515']:
 print(docs[n]['detail']['owner'])
 print(next(m['author'] for m in docs[n]['detail']['messages'] if m.get('author',{}).get('_account_id')==38903))
refs=Counter()
for p in Path("data").glob('*.json'):
 try: doc=json.loads(p.read_text())
 except: continue
 if 'detail' not in doc: continue
 for row in (doc['detail']['messages']+[a for l in doc["comments"].values() for a in l]):
  msg=row.get('message','')
  if re.search(r'\b(archon|spren|sword nimi|swordnimi)\b',msg,re.I):
   for l in msg.splitlines():
    if re.search(r'\b(archon|spren|sword nimi|swordnimi)\b',l,re.I):refs[l[:160]]+=1
print(len(refs))
print(refs.most_common(15))
PY
````

## 297. Assistant update

````text
The frozen pool contains 2,897 eligible reports. Seed `202611` selected 85 merged and 15 abandoned reports across 66 projects, with 3,018 raw messages and comments. Some build results appear under personal names, so I’m checking the message content and account metadata before assigning labels.
````

## 298. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
print(Counter(basic(a) for a in events))
print(Counter(a['change_number'] for a in candidates))
print("display names")
print(Counter((a.get('author',{}).get('name'),a.get('author',{}).get('display_name')) for doc in docs.values() for a in doc['detail']['messages'] if re.search(r'bot|agent|\bci\b|jenkins|autom|ai\]',a.get('author',{}).get('display_name',''),re.I)))
for i in sorted(ci_ids-{22348}):
 xs=[a for a in events if a['author_id']==i]
 print(i,'|',Counter(re.sub(r'Patch Set \d+:\s*','',e['text']).strip()[:16] for e in xs).most_common(6))
print(Counter((' '.join(a['text'].split())[:15]) for a in events if a['author_id']==22348).most_common(5))
PY
````

## 299. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
show(1,709,185)
PY
````

## 300. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
show(710,897,125)
for i in [31,119,184,262,287,515,585,586,587,629,635]:
 a=ev[i];print(i, a['file'],a['line'],a['text'][:140])
print('Upload history')
print([(e['patch_set'],e['author_id']) for e in events if e['change_number']=='1000897' and e['tag'].endswith(('newPatchSet','newWipPatchSet'))])
PY
````

## 301. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
show(898,1645,128)
PY
````

## 302. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
show(1646,2430,114)
print(Counter(a['source'] for a in candidates if a['record_no']>1645))
PY
````

## 303. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
show(2431,3018,90)
PY
````

## 304. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
def details(nums,l=500):
 for i in nums:
  a=ev[i];txt=a['text']
  print(i,a['timestamp_utc'][:16],a['file'][-22:],a['line'],(" ".join(txt.split()) if len(txt)<=l else " ".join((txt[:l//2]+" ... "+txt[-l//2:]).split())))
details([196,288,585,586,587,737,744,748,749,751,752,753,773,774,1187,1188,1189,1222,1274,1357,1358,1407,1414,1441,1593,1601,1611,1612,2353,2358,2360,2361,2362,2366,2368,2373,2374,2391,2394,2420,2422,2425,2432,2434,2436,2453,2463,2464,2466,2522,2545,2579,2871,2877,2880,2902,2903],330)
print('ps uploaded by')
for n in ["1015791","1006960","1012283","1001459","971174"]:
 print(n,docs[n]['detail']['owner']['_account_id'],[(a['patch_set'],a['author_id'])for a in events if a['change_number']==n and a['tag'].endswith(('newPatchSet','newWipPatchSet'))][:14])
PY
````

## 305. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
for i in [629,709,730,733,740,744,748,752,1187,1188,1189,1407,1441,1443,2358,2360,2361,2362,2366,2425,2432,2463,2466]:
 a=ev[i];print(i,a['timestamp_utc'][:16],a['file'][-15:],a['line'], a['parent'][:8],a['reply'],str(a['text'])[:67].replace('\n',' '))
print('upload #18',[(a['record_no'],a['timestamp_utc'][:16]) for a in events if a['change_number']=='1000897' and a['patch_set']==18 and a['tag'].endswith('PatchSet')])
print(ev[2432]['text'][:675],ev[1407]['text'][:260]);print('tied date duplicates')
print([(k[0],k[-1][:52],v)for k,v in Counter((a['change_number'],a['author_id'],a['file'],a['line'],a['patch_set'],a['text']) for a in candidates).items() if v>1])
print('non owner CI possible automation',Counter((e['author_id'],e['username']) for e in candidates if re.search(r'\[bot\]|review agent|generated by|generated review|automated review|bot comment|automated code|assisted by|generated using|Kiro|Claude',e['text'],re.I)))
PY
````

## 306. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
for i in [31,1188,1278,1404,1407,1414,1593,1612,2353,2545,2664,2667,2668,2758]:
 a=ev[i]; prior=next((e for e in events if a['reply']==e['record_id']),None)
 print(i,a['text'][-160:].replace('\n',' '), 'parent', (prior['text'][:85] if prior else '-'))
print('owner different uploader comments')
for n in docs:
 uploaders={a['author_id'] for a in events if a['change_number']==n and a['tag'].endswith(('newPatchSet','newWipPatchSet'))}
 for u in uploaders-{docs[n]['detail']['owner']['_account_id']}:
  print(n,u,[a['record_no'] for a in candidates if a['change_number']==n and a['author_id']==u][:8])
print('Unusual count notices',Counter(' '.join(a['text'].split()).partition(':')[2][:60]for a in events if basic(a)=='Vote only').most_common(16))
PY
````

## 307. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
for n in ['894939','980353','1015791']:
 for a in events:
  if a['change_number']==n and (a['source']=='comment' or a['tag'].endswith(('newPatchSet','newWipPatchSet'))):print(a['record_no'],a['author_id'],a['timestamp_utc'][:16],a['text'][:85].replace('\n',' '))
print('message links')
for i in [585,586,631,635,1222,1358,1441,2358,2360,2361,2362,1612,2425,2466]:
 a=ev[i]
 print(i,[(b['record_no'],b['text'][:25]) for b in events if b['parent'] and b['parent']==(a['parent'] or a['record_id'])][:8])
PY
````

## 308. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
ann={}
def mark(label,category,reason,ids):
 for i in map(int,ids.split()):
  assert i not in ann and not basic(ev[i]),i
  ann[i]=(label,category,reason)
def yes(category,reason,ids):mark("include",category,reason,ids)
def no(category,reason,ids):mark("exclude",category,reason,ids)
yes('review','Concrete question, assessment or proposed change to behavior, implementation or design.',"""
29 32 34 196 499 728 729 735 741 745 748 751 752 756 759 760 761 768 769 771 772 773 774 776 777 778 784 787 789
791 793 795 797 800 803 805 806 809 813 816 822 825 827 1035 1036 1103 1108 1110 1173
1269 1273 1274 1278 1286 1290 1294 1357 1403 1405 1410 1411 1412 1414 1418 1419 1421 1443
1483 1485 1487 1490 1580 1583 1587 1590 1591 1593 1597 1598 1601 1606 1611 1614 1616 1619 1622 1623
2360 2363 2368 2439 2445 2471 2479 2501 2503 2505 2508 2511 2514 2515 2519 2522 2524 2527 2531 2532 2535 2537 2539 2541 2542 2543
2546 2548 2550 2551 2552 2555 2558 2559 2561 2564 2565 2567 2569 2571 2573 2575 2577 2579 2582 2586 2590 2592 2597 2601
2604 2607 2609 2612 2615 2619 2621 2623 2624 2627 2628 2631 2634 2636 2638 2641 2643 2645 2646 2647 2650 2652 2656 2658
2660 2664 2667 2668 2670 2673 2676 2679 2680 2814 2816 2871 2873 2875 2877 2878 2880 2902 2903
""")
yes("tests","Specific test, CI finding, validation result, compatibility issue or request for coverage.","""
69 262 701 708 724 725 856 857 1261 1263 1266 1267 1391 1394 1395 1398 1477 1585
2375 2391 2394 2432 2434 2436 2467 2469 2473 2476 2481 2483 2485 2487 2489 2491 2494 2496 2498
""")
yes("documentation","Actionable feedback on wording, code comments, release notes, documentation, workflow metadata or issue tracking.","""
28 118 697 704 705 712 713 718 719 720 918 1257 1259 1282 1284 1288 1292 1389 1390 1392
1440 1471 1473 1475 1478 1481 1500 1609 2580 2584 2588 2594 2681 2684 2687 836
""")
no("acknowledgment","Thanks, bare approval, agreement or resolution without new feedback.","""
31 218 260 300 315 546 737 821 845 919 1174 1399 1442 1582 1588 1596 1605 1607 1618 1621 1625 1627
2338 2340 2357 2424 2427 2433 2435 2437 2443 2461 2475 2477 2500 2506 2510 2517 2520 2529 2534 2538 2545 2554 2608 2648 2653 2655 2661 2665 2872
""")
no("rerun","Command to start or rerun CI, possibly with a short status note. No actionable technical analysis.","""
70 72 185 238 288 345 493 516 607 1130 1277 1306
2329 2330 2331 2359 2369 2377 2378 2379 2380 2381 2382 2383 2386 2397 2398 2399 2408 2428 2430 2431
2440 2441 2448 2449 2450 2452 2454 2459 2460 2700 2720 2788 2813 2834 2921
""")
no("coordination","Vote explanation, expedited approval, request for review, tracking or thread management only.","""
119 184 287 390 515 587 699 744 749 753 798 802 1129 1187 1188 1270 1272 1305 1404 1408 2353 2366 2373 2374 2420 2422
2453 2462 2464 2719 2756 2758 2997
""")
no("summary","Wraps a linked review or restates a finding without adding a distinct point.","585 586 1222 1358 1441 1612 2358 2425 2463 2466")
no("vote","Vote withdrawal or count notice only.","1216 1363 1535")
no("duplicate","Reformatted repost of the same review as record 2360 by the same person on PS17. Keep the earliest.","2361 2362")
no("implementer","Explanation of the contributor’s own PS2 release edit made at the same time.","1189")
no("implementer","Review participant explicitly relays the change owner's reply without adding an independent assessment.","1407")
no("implementer","This contributor took over uploads 18–31 on 1000897. Implementation updates and answers to reviewers from this phase are author-side discussion.","""
629 631 635 649 650 652 661 668 669 671 675 682 687 690 709 710 711 714 715 716 717 721 722 723 726 727 730 731 732 733 734 736 738 739 740 742 743 762 763 764 765 766 767 770 775 779 780 781 782 783 785 786 807 811 812 814 815 817 818 819 820 823 824 826 828
""")
print('manual',len(ann),Counter(a[0] for a in ann.values()))
for a in candidates:
 if a['record_no'] not in ann: print(a['record_no'],a['text'][:100])
PY
````

## 309. Assistant update

````text
Two reports account for much of the discussion. On one, a reviewer later took over uploading revisions. I’m counting that person’s earlier review suggestions and separating their later implementation replies. I’ll also show how much that distinction affects the score.
````

## 310. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
ci_ids={22348,34853,33746,15670,32912,14384,22248,34420,38252,35822,34318,39082,39096,38702,38352,38770,38710,39323,38914,29716,9845,38609,37792,21863,38833,23613,39087,39391,29122,37025}
def basic(a):
 if a['tag'].startswith('autogenerated:gerrit:'):return 'Gerrit event'
 if a['author_id'] in ci_ids:return 'CI report'
 if a['author_id']==38903:return 'Declared review agent'
 if a['owner_id']==a['author_id']:return 'Change owner'
 t=" ".join(a['text'].split())
 if a['source']=='message':
  if re.fullmatch(r'Patch Set \d+:(?: (?:Code-Review|Workflow|Verified|Review-Priority)[+-]\d+)*(?: \(\d+ comments?\))?',t):
   return 'Count notice' if 'comment' in t else 'Vote only'
 return ''
candidates=[a for a in events if not basic(a)]
def show(start,end,limit=190):
 last=None
 for a in candidates:
  i=a['record_no']
  if not start<=i<=end:continue
  n=a['change_number']
  if n!=last:print('--',n,info[n]['subject'][:48]);last=n
  s=' '.join(a['text'].split())
  print(i,('M' if a['source']=='message' else 'R' if a['reply'] else 'C')+str(a['patch_set']),a['author_id'],s[:limit],('…'+str(len(s)) if len(s)>limit else ''))
ann={}
def mark(label,category,reason,ids):
 for i in map(int,ids.split()):
  assert i not in ann and not basic(ev[i]),i
  ann[i]=(label,category,reason)
def yes(category,reason,ids):mark("include",category,reason,ids)
def no(category,reason,ids):mark("exclude",category,reason,ids)
yes('review','Concrete question, assessment or proposed change to behavior, implementation or design.',"""
29 32 34 196 499 728 729 735 741 745 748 751 752 756 759 760 761 768 769 771 772 773 774 776 777 778 784 787 789
791 793 795 797 800 803 805 806 809 813 816 822 825 827 1035 1036 1103 1108 1110 1173
1269 1273 1274 1278 1286 1290 1294 1357 1403 1405 1410 1411 1412 1414 1418 1419 1421 1443
1483 1485 1487 1490 1580 1583 1587 1590 1591 1593 1597 1598 1601 1606 1611 1614 1616 1619 1622 1623
2360 2363 2368 2439 2445 2471 2479 2501 2503 2505 2508 2511 2514 2515 2519 2522 2524 2527 2531 2532 2535 2537 2539 2541 2542 2543
2546 2548 2550 2551 2552 2555 2558 2559 2561 2564 2565 2567 2569 2571 2573 2575 2577 2579 2582 2586 2590 2592 2597 2601
2604 2607 2609 2612 2615 2619 2621 2623 2624 2627 2628 2631 2634 2636 2638 2641 2643 2645 2646 2647 2650 2652 2656 2658
2660 2664 2667 2668 2670 2673 2676 2679 2680 2814 2816 2871 2873 2875 2877 2878 2880 2902 2903
""")
yes("tests","Specific test, CI finding, validation result, compatibility issue or request for coverage.","""
69 262 701 708 724 725 856 857 1261 1263 1266 1267 1391 1394 1395 1398 1477 1585
2375 2391 2394 2432 2434 2436 2467 2469 2473 2476 2481 2483 2485 2487 2489 2491 2494 2496 2498
""")
yes("documentation","Actionable feedback on wording, code comments, release notes, documentation, workflow metadata or issue tracking.","""
28 118 697 704 705 712 713 718 719 720 918 1257 1259 1282 1284 1288 1292 1389 1390 1392
1440 1471 1473 1475 1478 1481 1500 1609 2580 2584 2588 2594 2681 2684 2687 836
""")
no("acknowledgment","Thanks, bare approval, agreement or resolution without new feedback.","""
31 218 260 300 315 546 737 821 845 919 1174 1399 1442 1582 1588 1596 1605 1607 1618 1621 1625 1627
2338 2340 2357 2424 2427 2433 2435 2437 2443 2461 2475 2477 2500 2506 2510 2517 2520 2529 2534 2538 2545 2554 2608 2648 2653 2655 2661 2665 2872
""")
no("rerun","Command to start or rerun CI, possibly with a short status note. No actionable technical analysis.","""
70 72 185 238 288 345 493 516 607 1130 1277 1306
2329 2330 2331 2359 2369 2377 2378 2379 2380 2381 2382 2383 2386 2397 2398 2399 2408 2428 2430 2431
2440 2441 2448 2449 2450 2452 2454 2459 2460 2700 2720 2788 2813 2834 2921
""")
no("coordination","Vote explanation, expedited approval, request for review, tracking or thread management only.","""
119 184 287 390 515 587 699 744 749 753 798 802 1129 1187 1188 1270 1272 1305 1404 1408 2353 2366 2373 2374 2420 2422
2453 2462 2464 2719 2756 2758 2997
""")
no("summary","Wraps a linked review or restates a finding without adding a distinct point.","585 586 1222 1358 1441 1612 2358 2425 2463 2466")
no("vote","Vote withdrawal or count notice only.","1216 1363 1535")
no("duplicate","Reformatted repost of the same review as record 2360 by the same person on PS17. Keep the earliest.","2361 2362")
no("implementer","Explanation of the contributor’s own PS2 release edit made at the same time.","1189")
no("implementer","Review participant explicitly relays the change owner's reply without adding an independent assessment.","1407")
no("implementer","This contributor took over uploads 18–31 on 1000897. Implementation updates and answers to reviewers from this phase are author-side discussion.","""
629 631 635 649 650 652 661 668 669 671 675 682 687 690 709 710 711 714 715 716 717 721 722 723 726 727 730 731 732 733 734 736 738 739 740 742 743 762 763 764 765 766 767 770 775 779 780 781 782 783 785 786 807 811 812 814 815 817 818 819 820 823 824 826 828
""")
rules={
'Gerrit event':'Gerrit upload, metadata or lifecycle event, including copied votes and status notices.',
'CI report':'Automated CI job, build, log or merge-status notification. Judged by message pattern, tag and account metadata.',
'Declared review agent':'Gerrit display name explicitly identifies Archon as a review agent.',
'Change owner':'Posted by the Gerrit owner rather than an outside reviewer.',
'Count notice':'Gerrit comment count with no additional prose. Evaluate the linked comments separately.',
'Vote only':'Only a patch set header and votes.'}
boundary=set(map(int,"119 184 262 288 515 585 586 699 744 771 856 857 1129 1187 1188 1189 1222 1270 1272 1278 1305 1357 1358 1404 1407 1414 1593 1609 1611 1612 2353 2358 2360 2361 2362 2373 2374 2394 2422 2425 2463 2464 2466 2522 2545 2719 2758".split()))
ref=[]
for a in events:
 i=a['record_no']
 if i in ann:
  m,why,reason=ann[i]
 else: 
  why=basic(a); m='exclude'; reason=rules[why]
 row={k:a[k] for k in ('change_number','source','record_id','record_no','timestamp_utc','author_id','patch_set','file','line')}
 row.update(manual=m,manual_category=why,reason=reason,boundary_case=int(i in boundary or why=='implementer'))
 ref.append(row)
key=lambda row:(row['change_number'],row['source'],row['record_id'])
assert len({key(x) for x in ref})==len(ref)==len(events)
assert len(ann)==len(candidates)
assert all(a['timestamp_utc']>'2026-10-21 09:16:00' for a in ref if a['change_number']=='1000897' and a['manual_category']=='implementer')
assert [key(a) for a in ref]==[key(a) for a in read(base/'raw_records.csv')]
print(Counter(x['manual_category'] for x in ref))
print(Counter(x['change_number'] for x in ref if x['manual']=='include'))
save(base/'manual_reference.csv',ref)
rubric="""# Independent reference for the 100-report holdout

The unit is one Gerrit message or one published comment, keyed by change number, source and record ID. The manual pass used raw JSON, including user metadata, thread links, timestamps and patch set events. No predictions on these reports were used. This is a single assistant adjudication using the agreed metric. It is not an independent multi-reviewer consensus.

I grouped unambiguous negatives by authorship, event type, repeated CI template and literal vote or comment-count text. I individually adjudicated the remaining 466 records by reading their content and, for ambiguous cases, checking the surrounding thread. The raw export uses a local record number for convenience. The original JSON files retain full account metadata.

Count a reviewer's concrete finding, question, evaluation, test result, design or implementation suggestion, requested test, documentation or commit correction, including meaningful follow-ups. Count separate suggestions on different lines. A human reviewer can use an AI tool. Exclude declared review agents and CI output even if the account name appears personal. Exclude acknowledgments, bare approvals, votes, job commands, coordination alone, thread management and Gerrit lifecycle messages. Keep technical CI analysis distinct from requests for a rerun. Count actual findings once, omitting announcements that merely point to the same finding and reformatted reposts.

Exclude the owner's messages and author-side responses. Consider the role at posting time when another contributor takes over a change. For 1000897, the uploader of patch sets 18–31 had contributed review suggestions earlier. Keep those earlier suggestions, exclude later reports of changes made, replies and implementation status. Exclude a contributor explaining their own simultaneous patch edit and a forwarded owner reply. Merely uploading a patch set does not disqualify a person from offering independent findings. A boundary flag marks role or interpretation decisions for further review. Decisions are binary and all are retained in the primary evaluation.

Compare against review_comment_count eligibility. A prediction is positive only when the existing classifier includes the record. Count an uncertain prediction as a non-inclusion and also report the number of uncertain predictions. Pool counts over all raw records and give sensitivity checks for the long discussions and manual boundaries.
"""
(base/'rubric.md').open('x').write(rubric)
freeze={'reference_frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':len(ref),'checksums':{name:digest(base/name) for name in ['manual_reference.csv','raw_records.csv','rubric.md','snapshot.json']}}
(base/'reference_lock.json').open('x').write(json.dumps(freeze,indent=2)+'\n')
print(freeze)
PY
````

## 311. Command · completed · exit 0

````text
sed -n '1,218p;300,390p' classify_comments.py; git status --short
````

## 312. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
from classify_comments import classify_report
key=lambda row:(str(row['change_number']),row['source'],row['record_id'])
preds={key(a):a for doc in docs.values() for a in classify_report(doc)}
ref=read(base/'manual_reference.csv')
print(Counter((a['manual'],preds[key(a)]['decision'])for a in ref))
print(Counter((a['manual_category'],preds[key(a)]['category'])for a in ref if a['manual']=='exclude' and preds[key(a)]['decision']=='included'))
print(Counter(preds[key(a)]['reason'] for a in ref if preds[key(a)]['decision']=='uncertain'))
print('false negatives')
for a in ref:
 if a['manual']=='include' and preds[key(a)]['decision']!='included':print(a['record_no'],preds[key(a)]['reason'],ev[int(a['record_no'])]['text'][:80])
print('false positive ids')
print(' '.join(a['record_no'] for a in ref if a['manual']=='exclude' and preds[key(a)]['decision']=='included'))
print(Counter((a['author_id'],preds[key(a)]['category']) for a in ref if a['manual_category']=='CI report').most_common(60))
PY
````

## 313. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sample=read(base/'sample.csv')
docs={r["change_number"]:json.loads(Path("data",r['change_number']+".json").read_text()) for r in sample}
info={r['change_number']:r for r in sample}
events=[]
for n,doc in docs.items():
 d=doc['detail']; owner=d['owner']['_account_id']
 for src,path,obj in [('message','',m) for m in d['messages']]+[('comment',path,cc) for path,lst in doc['comments'].items() for cc in lst]:
  a=obj.get('author') or {}
  events.append(dict(change_number=n,source=src,record_id=obj['id'],timestamp_utc=obj.get('date') or obj.get('updated'),record_no=len(events)+1,author_id=a.get('_account_id',''),author_name=a.get('name',''),author_tags=' '.join(a.get('tags',[])),username=a.get('username',''),owner_id=owner,tag=obj.get('tag',''),file=path,line=obj.get('line',''),patch_set=obj.get('_revision_number',obj.get('patch_set','')),reply=obj.get('in_reply_to',''),parent=obj.get('change_message_id',''),text=obj.get('message','')))
ev={a['record_no']:a for a in events}
from classify_comments import classify_report
pre={a['record_id']:a for doc in docs.values() for a in classify_report(doc)}
print('CI true details')
for idx in [1959,2035,1306,688,631,2360,2329,2330]:
 a=pre[ev[idx]['record_id']]; print(idx, a['category'],a['display_name'],a['reason'],a['clean_text'][:90])
print("summary check")
for a in pre.values():
 if a['decision']=='uncertain' and a['author_id']==22348:print(a['change_number'],a['summary_count'],a['linked_comment_count'],a['raw_text'][:53].replace('\n',' '))
print("unusual raw comments by Zuul")
for a in events:
 if a['author_id']==22348 and a['source']=='comment':print(a['record_no'],a['text'][:75])
PY
````

## 314. Command · completed · exit 0

````text
sed -n '216,303p' classify_comments.py; ls -lh data/validation/unseen_100; git status --short
````

## 315. Command · completed · exit 0

````text
cat > validate_comments.py <<'PY'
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
PY
.venv/bin/python validate_comments.py; cat data/validation/unseen_100/baseline/{metrics,error_patterns}.csv
````

## 316. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
print(Counter((int(i['manual_count'])>0,int(i['review_comment_count'])>0)for i in rr))
print(Counter(x["decision"] for x in allrows if x["manual_category"]=="CI report"))
print("reports with errors",sum(int(x['FP'])>0 for x in rr))
for a in sorted(rr,key=lambda a:-int(a['FP']))[:32]:
 print(a['change_number'],a['project'],a['manual_count'],a['review_comment_count'],a['FP'],a['uncertain'])
print('uncertain',Counter(i['manual_category'] for i in allrows if i['decision']=='uncertain'))
print('FP per case')
for n in ['971174','1000897']:print(n,Counter(x['manual_category']for x in fp if x['change_number']==n))
print("recheck",Counter(x['raw_text'][:30] for x in fp if x['manual_category']=='rerun'))
print("automated")
for a in read(out/'automation.csv')[:12]:print(a)
for a in allrows:
 if a["record_no"] in ['1959','2035','629','714','315','287','585','2361','1222','2357','1357','2462','2756','748','752']: print(a['record_no'],a['outcome'],a['url'],a['raw_text'][:70].replace('\n',' '))
print('nonowner role',Counter((i["manual_category"],i["decision"]) for i in allrows if i['author_id']=='39212'))
PY
````

## 317. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
r=defaultdict(list)
for f in Path('data').glob('*.json'):
 if not f.stem.isdecimal():continue
 try:d=json.loads(f.read_text())
 except:continue
 for e in d['detail']['messages']+[x for batch in d['comments'].values() for x in batch]:
  id_=e.get('author',{}).get('_account_id')
  if id_ in {39082,39087}: r[id_].append((f.stem,e))
for aid,items in r.items():
 print(aid,len(items),len(set(n for n,e in items)),Counter(' '.join(e['message'].split()).partition(':')[2].strip()[:28] for n,e in items).most_common(10))
 print('others', [(n,e['message'][:86])for n,e in items if 'AlletraMP' not in e['message']][:4])
print('FP outside long',Counter(x['manual_category']for x in fp if x['change_number'] not in ['971174','1000897']))
print('CI',[(x['author_id'],x['author_name'],x['display_name'],x['included'])for x in read(out/'automation.csv')if int(x['included'])>0])
print('mnasim',Counter((x['manual'],x['decision'])for x in allrows if x['tag']=='mnasim-review-replies'))
print('KIRO',Counter((x['manual'],x['decision'])for x in allrows if x['tag']=='kiro-holistic-topic-review'))
print('metrics',sum(int(i['manual_count'])==int(i['review_comment_count'])for i in rr))
print('source',Counter((x['source'],x['manual_category'])for x in fp))
PY
````

## 318. Assistant update

````text
The classifier counted 395 records, compared with 253 in the frozen manual review. That gives 142 false positives and no observed false negatives. Two reports account for 113 of those errors. I’ll verify the totals independently and include results with those two reports set aside so you can see their influence.
````

## 319. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
from collections import Counter
print('exact',Counter(i["difference"] for i in rr))
print('zero raw cases',len([i for i in rr if i['TP']=='0' and i['FP']=='0']))
for n in ["971174","1000897"]:
 s=[x for x in allrows if x['change_number']==n]
 print(n,len(s),Counter(x["outcome"] for x in s))
print("ci false positives",Counter((x["author_id"],x["raw_text"].splitlines()[2]) for x in fp if x["manual_category"]=="CI report"))
print('before close trigger',[(r['record_no'],r['change_number'],r['raw_text'][:80]) for r in fp if r['manual_category']=='coordination' and r['change_number'] not in ['1000897','971174']])
print("author-post differences",Counter(r['manual_category'] for r in fp if r["author_id"]=="39212"))
print("notice issues",[(a["change_number"],a["manual_category"])for a in allrows if 'Announced count' in a['classifier_reason']])
print('held out rates',round(142/395*100,1),round(113/142*100,1),round(395/253-1,4))
PY
````

## 320. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
from tempfile import TemporaryDirectory
from classify_comments import export
import shutil
sample=read(base/'sample.csv')
numbers={row["change_number"] for row in sample}
assert len(numbers)==100 and not numbers.intersection({r['change_number'] for r in read(Path('data/analysis/first_200/report_counts.csv'))})
key=lambda r:(r['change_number'],r['source'],r['record_id'])
labels=read(base/'manual_reference.csv')
raw=read(base/'raw_records.csv')
with TemporaryDirectory() as folder:
 tmp=Path(folder)
 for n in numbers:
  (tmp/(n+'.json')).symlink_to(Path('data',n+'.json').resolve())
 shutil.copyfile(base/'sample.csv',tmp/'sample.csv')
 export(tmp/'sample.csv',tmp/'fresh')
 cl=read(tmp/'fresh/classified_comments.csv')
 counts=read(tmp/'fresh/report_counts.csv')
 assert {r["change_number"]:r["review_comment_count"] for r in counts}=={r["change_number"]:r["review_comment_count"] for r in rr}
 assert {key(r):r['decision'] for r in allrows}=={key(r):r['decision'] for r in cl}
 assert {key(r):r['text']for r in raw}=={key(r):r['raw_text']for r in cl}
 pos={key(x)for x in cl if x['decision']=='included'}
 ref={key(x)for x in labels if x['manual']=='include'}
 total=set(map(key,raw))
 assert len(total)==len(cl)==len(labels)==len(raw)==len(allrows)
 assert pos-ref==set(map(key,fp)) and ref-pos==set(map(key,read(out/'false_negatives.csv')))
 print("recount",len(pos&ref),len(pos-ref),len(ref-pos),len(total-(pos|ref)))
 print('prf1',len(pos&ref)/len(pos),len(pos&ref)/len(ref),2*len(pos&ref)/(len(pos)+len(ref)))
print('inputs unchanged',digest(Path('classify_comments.py'))==json.loads((base/'snapshot.json').read_text())["classifier_sha256"])
# Look only for CI identities observed in the sample. Metrics use the 100 reports above.
universe=[r['change_number']for r in read(base/'eligible.csv')]+[r['change_number']for r in read(Path('data/analysis/first_200/report_counts.csv'))]
evidence=[]
for n in universe:
 doc=json.loads(Path('data',n+'.json').read_text())
 for a in doc['detail']['messages']+[m for f in doc['comments'].values() for m in f]:
  author=a.get('author') or {}
  aid=author.get('_account_id')
  if aid not in (39082,39087):continue
  head=re.sub(r'^Patch Set \d+:\s*','',a['message']).splitlines()[0]
  evidence.append(dict(change_number=n,in_validation=n in numbers,record_id=a['id'],timestamp=a.get('date') or a.get('updated'),author_id=aid,display_name=author.get('display_name'),tag=a.get('tag'),first_line=head,alletramp_build=bool('HPE AlletraMP' in head and 'CI' in head and 'Build ' in a['message'])))
print('automated output',Counter((i['author_id'],i['alletramp_build']) for i in evidence),Counter(i['author_id'] for i in evidence if i['in_validation']))
for aid in (39082,39087):
 print(aid,len({a["change_number"]for a in evidence if a["author_id"]==aid}))
save(base/'automation_evidence.csv',evidence)
PY
````

## 321. Command · completed · exit 0

````text
cat > test_validate_comments.py <<'PY'
import unittest
from unittest.mock import patch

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
PY
sed -i '' '/from unittest.mock import patch/d' test_validate_comments.py
.venv/bin/python -m unittest -q; git diff --check; git status --short; tail -1 data/download.log
````

## 322. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
from collections import Counter
print('categories matrix')
for c in Counter(a['manual_category'] for a in fp):
 print(c,Counter(a['change_number'] if a['change_number'] in {'971174','1000897'} else 'other' for a in fp if a['manual_category']==c))
print('uncertain reasons',Counter(a['classifier_reason'].partition(' of ')[0] for a in allrows if a['decision']=='uncertain'))
print('percent',253/345,2*253/(345+253))
print('touch',[(x["change_number"],x["url"])for x in rr if x["FP"]!="0"])
PY
````

## 323. Assistant update

````text
I reran the normal classifier export and matched all 3,018 records by change number, source and record ID. The totals agree. I also confirmed that the two accounts behind 18 missed build notices posted the same HPE CI templates on other downloaded reports. I’ll document the evidence without assuming those accounts are exclusively bots.
````

## 324. File edit · completed

````text
add $PROJECT/data/validation/unseen_100/findings.md
````

## 325. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
import tempfile
from validate_comments import evaluate
with tempfile.TemporaryDirectory() as temp:
 check=Path(temp)
 evaluate(base,Path('data'),check)
 print("byte-identical repeat",[(f.name,digest(f)==digest(out/f.name))for f in check.iterdir()])
for link in re.findall(r'\]\(([^)]+)\)',(base/'findings.md').read_text()):
 if link.startswith('https://'):assert any(r['url']==link for r in rr),link
 else: assert (base/link).is_file(),link
assert all(a["tag"]=='' for a in fp if a["manual_category"]=="CI report")
print('Checks passed. Number of manual boundary labels',sum(a["boundary_case"]=='1'for a in allrows))
print('Original version?',digest(Path('classify_comments.py'))==json.loads((base/'snapshot.json').read_text())['classifier_sha256'])
print('Report split',Counter(r['status'] for r in rr))
print('Paths', [p.name for p in base.iterdir()])
PY
````

## 326. Command · completed · exit 0

````text
git diff --check; git status --short; tail -1 data/download.log
````

## 327. Assistant reply

````text
# Classifier validation — 100 unseen reports

**The classifier achieved 64.05% precision, 100% recall and an F1 score of 78.09%.**

The main problem is overcounting. I found several recurring patterns that our original 200 reports didn't adequately expose, particularly CI notifications and contributors taking over implementation from the original change owner.

## 1. Validation sample

I froze the list of available downloads before sampling so that the ongoing download wouldn't affect reproducibility.

| Sampling detail | Value |
|---|---:|
| Reports downloaded at sampling time | 3,097 |
| Previously analyzed reports excluded | 200 |
| Eligible reports | 2,897 |
| Random seed | 202611 |
| Selected reports | 100 |
| Merged | 85 |
| Abandoned | 15 |
| Distinct projects | 66 |
| Raw messages | 2,242 |
| Raw comments | 776 |
| **Total records evaluated** | **3,018** |

I reviewed the raw discussions independently, grouped unambiguous records such as system events and build notifications, and individually assessed the remaining 466 records using their content, authorship and thread context.

I saved and froze the manual labels before running the existing classifier.

## 2. Classification performance

| Metric | Result |
|---|---:|
| Manually identified review comments | 253 |
| Classifier-identified review comments | 395 |
| True positives | 253 |
| False positives | 142 |
| False negatives | 0 |
| True negatives | 2,623 |
| **Precision** | **64.05%** |
| **Recall** | **100.00%** |
| **F1 score** | **78.09%** |

### Confusion matrix

| Manual classification | Predicted feedback | Predicted non-feedback |
|---|---:|---:|
| Actual feedback | 253 | 0 |
| Actual non-feedback | 142 | 2,623 |

The classifier overestimated the total number of review comments by **56.1%**.

There were also 213 uncertain predictions. I treated these as non-inclusions, consistent with our existing metric. All 213 were independently classified as non-feedback.

The observed 100% recall is encouraging, although we cannot assume perfect recall across the full dataset.

## 3. False positives — What went wrong?

| Reason | False positives |
|---|---:|
| Implementation replies from contributors other than the owner | 50 |
| Review coordination and approval messages | 33 |
| CI rerun commands | 20 |
| Unrecognized automated build notifications | 18 |
| Summaries repeating existing feedback | 10 |
| Acknowledgments and approval variations | 9 |
| Reformatted duplicate comments | 2 |
| **Total** | **142** |

### A. Contributors taking over implementation

[1000897 — StarlingX etcd migration](https://review.opendev.org/c/starlingx/ansible-playbooks/+/1000897) was the most interesting case.

| | Count |
|---|---:|
| Manual review comments | 50 |
| Classifier review comments | 108 |
| False positives | 58 |

A contributor initially participated as a reviewer, suggesting changes to IPv6 handling and migration logic.

Later, the same contributor took over uploading patch sets 18 through 31. The original Gerrit owner remained unchanged.

Consequently, our classifier counted implementation responses such as:

> Done. Removed the Co-Authored-By line.

> Rewrapped, nothing is over 72 columns now.

> Implemented your suggestion in patch set 19.

I counted their earlier substantive reviewer suggestions and excluded their later implementation responses.

**This exposes a limitation in our assumption that the Gerrit owner is the only person acting as an author.**

I also discovered the custom tag `mnasim-review-replies`. It appeared on 49 records, 42 of which were false positives.

### B. Unrecognized CI commands

[971174 — NetApp ASAr2 driver](https://review.opendev.org/c/openstack/cinder/+/971174) contained numerous third-party CI triggers.

Examples include:

```text
Run-NetApp-ASAr2 CI
Run-NetApp CI
Run-NetApp-ASAr2
run-NetApp CI
```

Our classifier handles standard `recheck` commands but missed these vendor-specific variations.

This report alone contributed **19 false positives** from CI commands.

### C. Approval and coordination messages

Several variations slipped through our existing rules.

| Report | Actual comment |
|---|---|
| [1014997](https://review.opendev.org/c/openstack/manila/+/1014997) | “LGTM, thank you Goutham” |
| [1015486](https://review.opendev.org/c/openstack/cinder/+/1015486) | “Single-approving a security issue.” |
| [1015450](https://review.opendev.org/c/wandertracks/wandertracks-web/+/1015450) | “archon can you review this please?” |
| [1013281](https://review.opendev.org/c/openstack/placement/+/1013281) | “generated patch, looks OK. fast-approving.” |
| [1015288](https://review.opendev.org/c/openstack/cinder/+/1015288) | “Fast-tracking a security fix.” |

The generated-patch approval pattern occurred across four separate reports.

### D. Summaries and duplicates

In report 1000897, a reviewer submitted an inline suggestion and an accompanying message:

> One suggested edit on place_unit_addresses.py for single-stack IPv6 support.

The classifier counted both records. I counted only the substantive inline suggestion because the accompanying message added no independent feedback.

In report 971174, a reviewer submitted essentially the same review three times within three minutes, changing its formatting. Our exact-text duplicate detection missed the two reformatted copies.

## 4. Previously unidentified automation

I found two account IDs responsible for all 18 automated build notifications incorrectly included as reviewer feedback.

| Account ID | Display name | False positives | Matching posts across frozen downloads |
|---|---|---:|---:|
| 39082 | Vijay Jatti | 15 | 44 |
| 39087 | Achintya Mishra | 3 | 10 |

Their messages follow templates such as:

```text
HPE AlletraMP Jenkins iSCSI CI

Build succeeded.

- OpenstackCI/Openstack_iSCSi_CI ...
```

The existing classifier misses them because their display names appear personal, their messages lack automation tags, and the build result follows a vendor-specific heading.

I checked these two IDs across the frozen 3,097 downloaded reports. All 54 observed posts followed HPE CI build templates.

That is strong evidence of automated posting. I would still avoid assuming that every future message from either account is automated.

### Other automation currently marked uncertain

| Account | Uncertain records |
|---|---:|
| YADRO TATLIN CI | 54 |
| Pure Storage Third-Party CI | 46 |
| HPE Nimble Storage CI | 15 |
| Hitachi CI | 10 |
| HPE 3PAR Storage FC CI | 8 |
| VMstore CI | 7 |

These were successfully kept out of our primary metric.

Archon Spren also produced no false positives.

## 5. False negatives

**I found no false negatives in the sample.**

I specifically checked borderline cases involving:

- Short but actionable inline corrections.
- Technical explanations accompanying acknowledgments.
- Reviewer replies within existing threads.
- CI failure diagnoses containing lengthy build logs.
- Human-submitted, AI-assisted review findings.

For example, report 971174 contained a lengthy comment diagnosing a storage cleanup failure and proposing changes to timeout handling. The classifier correctly retained it despite the extensive CI log content.

I also found six records tagged `kiro-holistic-topic-review`. Three contained distinct substantive findings, two repeated existing findings and one was a comment-count notification. Automatically excluding everything with that tag would discard legitimate feedback under our current definition.

## 6. How representative are these results?

Two unusually large discussions account for **113 of the 142 false positives (79.6%)**.

| Report | Manual count | Classifier count | False positives |
|---|---:|---:|---:|
| 1000897 | 50 | 108 | 58 |
| 971174 | 109 | 164 | 55 |
| Remaining 98 | 94 | 123 | 29 |

I calculated additional sensitivity results without changing any labels or classification rules.

| Evaluation | Precision | Recall | F1 |
|---|---:|---:|---:|
| All 100 reports | 64.05% | 100% | 78.09% |
| Excluding the two largest discussions | 76.42% | 100% | 86.64% |
| Excluding implementer-role judgments | 73.33% | 100% | 84.62% |
| Excluding all flagged borderline judgments | 79.73% | 100% | 88.72% |

The original 100-report evaluation remains our primary result.

### Impact at the report level

| Measure | Manual | Classifier |
|---|---:|---:|
| Reports receiving feedback | 23 | 34 |
| Reports receiving no feedback | 77 | 66 |
| Mean review comments | 2.53 | 3.95 |

The classifier produced exactly correct counts for 81 reports and overcounted 19.

This matters for our hypotheses, particularly H2. Changes with many revisions may accumulate more CI commands and implementation responses, potentially inflating the observed relationship between revision count and reviewer feedback.

## 7. Saved validation results

Everything is stored separately under `data/validation/unseen_100/`.

| File | Contents |
|---|---|
| [Sample CSV](./data/validation/unseen_100/sample.csv) | Selected 100 reports |
| [Sampling snapshot](./data/validation/unseen_100/snapshot.json) | Seed, sampling details and checksums |
| [Manual reference](./data/validation/unseen_100/manual_reference.csv) | Independent classification of all 3,018 records |
| [Classification rubric](./data/validation/unseen_100/rubric.md) | Manual inclusion and exclusion criteria |
| [False positives](./data/validation/unseen_100/baseline/false_positives.csv) | All 142 errors with text and reasons |
| [False negatives](./data/validation/unseen_100/baseline/false_negatives.csv) | Empty, with column headers preserved |
| [Uncertain records](./data/validation/unseen_100/baseline/uncertain.csv) | All 213 uncertain predictions |
| [Full comparison](./data/validation/unseen_100/baseline/comparison.csv) | Manual and classifier decisions side by side |
| [Per-report comparison](./data/validation/unseen_100/baseline/reports.csv) | Counts for every selected report |
| [Metrics](./data/validation/unseen_100/baseline/metrics.csv) | Primary and sensitivity results |
| [Automation evidence](./data/validation/unseen_100/automation_evidence.csv) | Additional evidence for the two CI accounts |
| [Detailed findings](./data/validation/unseen_100/findings.md) | Complete validation write-up |
| [Validation script](./validate_comments.py) | Reproducible evaluation against frozen labels |

All 42 automated tests passed. I independently reran the existing classifier export and verified that the validation results reproduced exactly.

**No classification rules or previous analysis results were changed.**

One methodological caveat is that this is a single independent assessment using our agreed definition of feedback. The borderline cases would benefit from additional human adjudication. If we refine the rules using these findings, we should reserve another unseen sample for the final evaluation.
````

## 328. Prompt

````text
64% precision is quite low. Good thing we checked this before running everything on the full dataset

Lets improve the classifier based on these findings. Start with the vendor specific CI commands, automated build notifications, acknowledgements and review coordination messages

The contributor taking over implementation case is interesting. See if we can handle that using patch set upload history and conversation context without excluding genuine reviewer feedback from the same person

Also look into the duplicate and summary issue but be careful not to remove distinct comments just because they look similar

I dont want to overfit the rules to these 100 reports so avoid hardcoding specific change numbers, individual comments or contributor names. Flag ambiguous cases instead

Add regression tests and rerun the validation against the same frozen labels. Show me the before and after metrics, examples of what got fixed and anything we're still getting wrong. Keep the original validation results untouched

We'll use another completely unseen sample for the final evaluation once the download finishes
````

## 329. Assistant update

````text
I’ll check the current rules and frozen baseline, then add narrow checks for the recurring errors. I’ll test that genuine feedback survives, rerun against the same labels in a separate folder, and leave the next unseen sample untouched.
````

## 330. Command · completed · exit 0

````text
pwd; git status --short; ls; cat classify_comments.py; cat test_classify_comments.py; cat validate_comments.py; ls data/validation/unseen_100; tail -1 data/download.log
````

## 331. Command · completed · exit 0

````text
find data/validation/unseen_100 -type f -exec shasum -a 256 {} + | sort; shasum -a 256 data/analysis/first_200/{report_counts,classified_comments,analysis_dataset}.csv
````

## 332. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
raw={r['record_no']:r for r in read(base/'raw_records.csv')}
for x in fp:
 i=x['record_no']; z=raw[i]
 if x['manual_category']=='CI report':
  if i in {'1959','2035','2152'}: print(i,repr(x['clean_text'][:400]))
 elif x['manual_category']=='rerun' and i!='1306':continue
 else:print(i,x['manual_category'][:4],z['patch_set'],'r' if z['reply'] else '-',('t' if z['tag'] else '-'),' '.join(x['clean_text'].split())[:95])
print('earlier fields',list(raw['119']))
PY
````

## 333. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
for aid in ['33746','32912','34318','38352','38770','38710','39323','35822','21863','39087','39082']:
 rows=[a for a in allrows if a['author_id']==aid and a['manual_category']=='CI report' and a['decision']!='excluded']
 print(aid,repr(rows[0]['clean_text'][:350]))
for i in [2360,2361,2362,2756]:
 print(i,repr(next(a for a in allrows if a['record_no']==str(i))['clean_text']))
print("multi contributor")
raw={r['record_no']:r for r in read(base/'raw_records.csv')}
for i in [730,711,733,734,811,738,740,714,823,824,770,781,786,1189,856,857]:
 a=raw[str(i)]
 p=next((x for x in raw.values() if x['record_id']==a['reply']),None)
 print(i, a['timestamp_utc'][:16],a['patch_set'],a['tag'],p and (p['author_id'],p['record_no'],p['text'][:45]))
print('tags',Counter((a['source'],a['tag']) for a in raw.values() if a['tag'] and not a['tag'].startswith('autogenerated:')))
PY
````

## 334. Assistant update

````text
I’ll use the structure of each build notice instead of blocking accounts by name. For contributors who upload revisions, I’ll check who uploaded the latest patch set at the time of the post and whether the text responds to review feedback. Uploading a revision alone won’t disqualify someone’s comments.
````

## 335. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 336. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 337. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 338. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')
raw=read(base/'raw_records.csv')
for x in raw:
 if x['change_number']=='1000897' and x['author_id']=='39212' and x['source']=='message' and x['patch_set'] not in ('8',):
  print(x['record_no'],x['timestamp_utc'][:16],x['patch_set'],x['tag'],x['text'][:75].replace('\n',' '))
PY
````

## 339. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 340. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q; .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised; cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 341. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r["outcome"] in ('FP','FN'):print(r['record_no'],r["manual_category"],' '.join(r["clean_text"].split())[:105])
print(Counter((x['manual_category'],x['classifier_category'])for x,y in zip(new,allrows) if x['decision']!=y['decision']))
print('prior200 delta')
from classify_comments import classify_report
pr=read(Path("data/analysis/first_200/classified_comments.csv"))
old={(r["change_number"],r["record_id"]):r for r in pr}
for n in sorted({k[0] for k in old}):
 for r in classify_report(json.loads(Path('data',n+'.json').read_text())):
  orig=old[n,r["record_id"]]
  if (orig['decision']=='included')!=(r['decision']=='included'):print(n,orig['category'],r['category'],r['clean_text'][:120])
PY
````

## 342. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from classify_comments import REVIEW_CUE
for row in new:
 if row["outcome"]=='FP' and row['manual_category']=='implementer':
  t=row['clean_text']; print(row['record_no'],[t[max(0,m.start()-25):m.end()+30] for m in REVIEW_CUE.finditer(t)],t[-110:])
print('CI flags')
print(Counter(x['classifier_reason'].split(' of ')[0]for x in new if x['decision']=='uncertain'))
print('admin groups')
for a in fp:
 if a['manual_category']=='summary':
  raw=read(base/'raw_records.csv');entry=next(r for r in raw if r['record_no']==a['record_no']);print(a['record_no'],[(e['record_no'],e['file'][:14])for e in raw if (entry['parent'] or entry['record_id'])==e['parent']])
PY
````

## 343. Assistant update

````text
The first pass cut false positives from 142 to 33 while retaining all 253 manually identified reviews. I’m now checking summaries and reposts. I’ll require supporting context such as a linked inline comment or a rapid repost by the same author on the same patch set, and test that changed numbers, negations and line-specific suggestions survive.
````

## 344. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 345. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q && .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised && cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 346. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r['outcome'] in ('FP','FN'):print(r['record_no'], r['outcome'], r['classifier_category'],r['manual_category'], " ".join(r['clean_text'].split())[:84])
print('was fp',Counter((x['manual_category'],x['classifier_category'])for x,y in zip(new,allrows) if y['outcome']=='FP'))
print('newly held',[(x['record_no'],x['classifier_reason']) for x,y in zip(new,allrows) if y['decision']=='included' and x['decision']=='uncertain'])
PY
````

## 347. Command · completed · exit 0

````text
git diff --stat; sed -n '42,122p;172,400p' classify_comments.py; cat test_validate_comments.py
````

## 348. Command · completed · exit 0

````text
git status --short; git diff -- classify_comments.py
````

## 349. Command · completed · exit 0

````text
sed -n '125,175p;205,250p;380,445p;480,585p' classify_comments.py; head -65 test_classify_comments.py; cat data/validation/unseen_100/rubric.md; cat data/validation/unseen_100/{baseline,revised}/metrics.csv
````

## 350. Assistant update

````text
The revised rules now count 19 false positives, down from 142, and still find all 253 labeled reviews. I’ll check the borderline cases and add paired tests where a small change in wording or context should change the decision.
````

## 351. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r['outcome'] in ('FP','FN') or r['manual_category']=='implementer' and r['decision']=='excluded' and r['classifier_category']=='implementer' or r['manual_category']=='summary' and r['decision']=='uncertain':
  print(r['record_no'], r['outcome'],r['manual_category'], r['classifier_reason'][:25], ' '.join(r['clean_text'].split())[:92])
PY
````

## 352. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
print(rr[0])
bef={r['record_no']:r for r in allrows}
print(Counter((bef[r['record_no']]['classifier_category'],r['classifier_category']) for r in new if bef[r['record_no']]['classifier_category']!=r['classifier_category']))
for r in new:
 if r['classifier_category']=='uncertain' and bef[r['record_no']]['outcome']=='FP' or r['record_no'] in ['2360','2362','2361','740','748','752','2432']: print(r['record_no'], r['classifier_reason'][:55], ' '.join(r['clean_text'].split())[:135])
PY
````

## 353. Command · completed · exit 0

````text
cat data/validation/unseen_100/revised/error_patterns.csv; sed -n '20,49p;91,105p;250,265p' classify_comments.py; grep -nE '^def |__main__|baseline|output_dir|sha256' validate_comments.py; head -1 data/analysis/first_200/classified_comments.csv
````

## 354. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r['record_no'] in ('824','734','740','714','699','1222','2361','2360','2362'): print(r['record_no'],r['patch_set'],r['tag'],r['author_id'],r['timestamp_utc'],r['clean_text'][:650])
print(Counter((r['manual_category'],r['classifier_category']) for r in new if r['classifier_category']=='bot'))
print(Counter(r['clean_text'].splitlines()[0] for r in new if r['classifier_reason'].startswith('Structured CI')))
PY
````

## 355. Command · completed · exit 0

````text
cat validate_comments.py
````

## 356. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
print(Counter(r['raw_text'].strip()[-55:] for r in new if r['classifier_reason'].startswith('CI command') and not r['clean_text']).most_common(30))
print([(r['record_no'],r['clean_text'][:150]) for r in new if r['classifier_category']=='operational' and r['clean_text'] and not r['classifier_reason'].startswith('CI')])
print([(r['record_no'],r['clean_text'][:90]) for r in new if r['classifier_category']=='acknowledgement' and r['record_no'] in {x['record_no'] for x in fp}])
PY
````

## 357. Command · completed · exit 0

````text
grep -nE 'uncertain|Build |comment|ci' test_classify_comments.py | tail -65; cat data/validation/unseen_100/baseline/error_patterns.csv
````

## 358. Command · completed · exit 0

````text
sed -n '92,173p' test_classify_comments.py; head -6 data/validation/unseen_100/revised/uncertain.csv | cut -c1-280
````

## 359. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 360. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 361. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q && .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised && cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 362. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r['outcome']=='FP' and r['manual_category']=='CI report':print(r['record_no'], r['clean_text'][:340])
print(Counter(r['classifier_category'] for r in new if r['manual_category']=='implementer'))
PY
````

## 363. Assistant update

````text
I found a regression in the build-notice check. Five one-line job results slipped through when I made room for human diagnoses after pasted logs. I’ll cover both formats in the tests. I’m also flagging tagged replies without clear evidence of an edit so they stay available for manual review.
````

## 364. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 365. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q && .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised && cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 366. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from classify_comments import classify_report
for n in ['1000897',next(x['change_number'] for x in new if x['record_no']=='1189')]:
 raw=json.loads(Path('data',n+'.json').read_text())
 idx={x['record_id']:x for x in new if x['change_number']==n}
 for row in classify_report(raw):
  r=idx[row['record_id']]
  if r['record_no']=='1189' or n=='1000897' and (r['author_id']=='39212' and (r['outcome']=='TP' or row['category']=='system' and row['patch_set'] in (18,19) or r['record_no'] in ('740','629','716'))): print(r['record_no'],r['patch_set'],r['source'],row['category'],row['latest_patch_set'],row['in_reply_to'],r['clean_text'][:95])
print(Counter((r['manual_category'],r['decision']) for r in new if r['record_no'] in {e['record_no'] for e in fp}))
PY
````

## 367. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from classify_comments import classify_report
data=Path('data')
older=read(data/'analysis/first_200/classified_comments.csv')
def ident(r):return str(r['change_number']), r['source'], r['record_id']
old={ident(r):r for r in older}
current=[row for r in read(data/'analysis/first_200/report_counts.csv') for row in classify_report(json.loads((data/(r['change_number']+'.json')).read_text()))]
assert set(old)==set(map(ident,current))
print(len(current),Counter(r['decision'] for r in older),Counter(r['decision'] for r in current))
for r in current:
 a=old[ident(r)]
 if (a['decision']=='included') != (r['decision']=='included'): print(a['change_number'],a['category'],r['category'],r['raw_text'][:160])
PY
````

## 368. File edit · completed

````text
add $PROJECT/test_classifier_context.py
````

## 369. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q; git diff --check; git status --short
````

## 370. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import ast
from classify_comments import repost_key
node=next(n for n in ast.walk(ast.parse(open("test_classifier_context.py").read())) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith("I have two"))
original=node.value
formatted=original.replace("\x60", "").replace("1. ", "").replace("2. ", "")
for text in (original,formatted):
 print(len(text.split()),repost_key(dict(scope='general',in_reply_to=None,patch_set=2,timestamp_utc='123',clean_text=text,source='message',author_id=2)))
PY
````

## 371. File edit · completed

````text
update $PROJECT/test_classifier_context.py
````

## 372. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q
````

## 373. Assistant update

````text
All 55 tests pass, including 13 new regression tests. I also reran the original 200 reports in memory. The same 137 posts still count as reviews, and the saved analysis files are unchanged. I’ll now check the remaining errors and save the before-and-after comparison alongside the revised results.
````

## 374. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
for r in new:
 if r['outcome']=='FP':print(r['record_no'],r['change_number'],r['source'],r['manual_category'],r['boundary_case'],r['clean_text'][:160].replace('\n',' '),r['reason'][:100])
print(Counter((r['classifier_reason'].split(' ',2)[0],r['manual_category']) for r in new if r['decision']=='uncertain'))
for rows in [rr,read(revised/"reports.csv")]:
 print(sum(r['difference']=='0' for r in rows),sum(int(r['review_comment_count'])>0 for r in rows),sum(int(r['manual_count'])>0 for r in rows))
 print([(r['change_number'],r['review_comment_count'],r['manual_count']) for r in rows if int(r['difference'])>0])
for r in new:
 if r['record_no'] in ('2432','716','748','315','287','2360','2362','2361'):print(r['record_no'],r['url'],r['raw_text'][:400])
PY
````

## 375. Command · completed · exit 0

````text
ls -l; cat data/validation/unseen_100/reference_lock.json; cat data/validation/unseen_100/baseline/classifier_sha256.txt; git diff --stat; git status --short --ignored | head -25
````

## 376. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from classify_comments import classify_report
for n in ['971174','1006960']:
 raw=json.loads(Path('data',n+'.json').read_text())
 idx={x['record_id']:x for x in new if x['change_number']==n}
 classified=list(classify_report(raw))
 for row in classified:
  r=idx[row['record_id']]
  if r['record_no'] in ('2463','2425','2466','1222'):
   print(r['record_no'],r['patch_set'],r['author_id'],row['change_message_id'],row['linked_comment_count'],r['clean_text'][:200])
   if row['change_message_id']: print([(s['patch_set'],s['author_id'],s['clean_text'][:60]) for s in classified if row['change_message_id']==s['change_message_id']][:4])
PY
````

## 377. Command · completed · exit 0

````text
cat test_validate_comments.py
````

## 378. Command · completed · exit 0

````text
sed -n '274,417p' classify_comments.py
````

## 379. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 380. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q && .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised && cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 381. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
print([r['clean_text'] for r in new if r['manual_category']=='acknowledgment' and r['decision']=='included'])
PY
````

## 382. File edit · completed

````text
update $PROJECT/classify_comments.py
````

## 383. File edit · completed

````text
update $PROJECT/test_classifier_context.py
````

## 384. Command · completed · exit 0

````text
.venv/bin/python -m unittest -q && .venv/bin/python validate_comments.py --output-dir data/validation/unseen_100/revised && cat data/validation/unseen_100/revised/{metrics,error_patterns}.csv
````

## 385. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from classify_comments import classify_report
data=Path('data')
older=read(data/'analysis/first_200/classified_comments.csv')
def ident(r):return str(r['change_number']), r['source'], r['record_id']
old={ident(r):r for r in older}
current=[row for r in read(data/'analysis/first_200/report_counts.csv') for row in classify_report(json.loads((data/(r['change_number']+'.json')).read_text()))]
assert set(old)==set(map(ident,current))
print(len(current),Counter(r['decision'] for r in older),Counter(r['decision'] for r in current))
for r in current:
 a=old[ident(r)]
 if (a['decision']=='included') != (r['decision']=='included'): print(a['change_number'],a['category'],r['category'],r['raw_text'][:160])
print(Counter((r['manual_category'],r['decision']) for r in new if r['record_no'] in {e['record_no'] for e in fp}))
print([(r['record_no'],r['url'],r['raw_text'][:116]) for r in new if r['record_no'] in ['1306','1174','1187']])
print(next(r['clean_text'][350:625] for r in new if r['record_no']=='2432'))
print(Counter((r['manual_category'], r['classifier_category']) for r in new if r['classifier_reason'].startswith("Uploader")))
print([r['raw_text'][:155] for r in new if r['record_no'] in {e['record_no'] for e in fp} and r['manual_category']=='CI report'][:1])
print([(r['decision'],r['record_no'],r['manual_category']) for r in new if r['record_no'] not in {e['record_no'] for e in fp} and r['outcome'] != ('TN' if r['manual']=='exclude' else 'TP')])

PY
````

## 386. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from validate_comments import key, write, digest, metrics
original={key(r): r for r in allrows}
revised_index={key(r): r for r in new}
assert len(original)==len(allrows)==len(revised_index)==len(new)==3018 and original.keys()==revised_index.keys()
assert digest(Path("classify_comments.py"))==(revised/"classifier_sha256.txt").read_text().strip()
assert (out/"classifier_sha256.txt").read_text().strip()==json.loads((base/"snapshot.json").read_text())["classifier_sha256"]
for r in read(base/'manual_reference.csv'):
 for k,v in r.items(): assert v==original[key(r)][k]==revised_index[key(r)][k]
deltas=[]
for k,r in original.items():
 b=revised_index[k]
 assert b['raw_text']==r['raw_text']
 if r['decision']==b['decision'] and r['classifier_category']==b['classifier_category']: continue
 change={field:r[field] for field in ('record_no','change_number','source','record_id','patch_set','timestamp_utc','manual','manual_category','boundary_case')}
 for col in ['outcome','decision','classifier_category','classifier_reason']:
  change['before_'+col]=r[col]
  change['after_'+col]=b[col]
 deltas.append(dict(**change,url=r['url'],raw_text=b['raw_text']))
write(revised/'decision_changes.csv',deltas)
def collect_summary(dirpath,entries):
 reports=read(dirpath/'reports.csv')
 m=metrics('all_records',entries)
 assert all(str(v)==read(dirpath/'metrics.csv')[0][k] for k,v in m.items())
 return dict(records=m['records'],TP=m['TP'],FP=m['FP'],FN=m['FN'],TN=m['TN'],uncertain=m['uncertain'],
    precision=m['precision'],recall=m['recall'],F1=m['F1'],reports=len(reports),review_comments=m['TP']+m['FP'],
    reports_with_reviews=sum(int(r['review_comment_count'])>0 for r in reports),
    exact_report_counts=sum(int(r['difference'])==0 for r in reports))
before,after=collect_summary(out,allrows),collect_summary(revised,new)
print(before,after)
write(revised/'before_after.csv',[dict(metric=k,before=v,after=after[k]) for k,v in before.items()])
summary=[]
for category,num in Counter(r['manual_category'] for r in fp).most_common():
 counts=Counter(revised_index[key(r)]['decision'] for r in fp if r['manual_category']==category)
 actual=sum(r['outcome']=='FP' and r['manual_category']==category for r in new)
 summary.append(dict(manual_category=category,original_fp=num,now_excluded=counts['excluded'],now_uncertain=counts['uncertain'],still_included=counts['included'],new_fp=actual-counts['included'],revised_fp=actual))
assert sum(r['revised_fp'] for r in summary)==after['FP']
write(revised/'error_changes.csv',summary)
print(Counter((d['before_outcome'], d['after_outcome'], d['after_decision']) for d in deltas))
print(Counter(r['manual_category'] for r in new if r['decision']=='uncertain'))
print(Counter((r['classifier_category'],r['decision']) for r in new if r['manual_category']=='implementer' and r['change_number']=='1000897' and r['author_id']=='39212' and original[key(r)]['outcome']=='FP'))
print(Counter(r['classifier_category'] for r in new if r['change_number']=='971174' and r['manual_category']=='rerun' and original[key(r)]['outcome']=='FP'))
PY
````

## 387. Assistant update

````text
Of the 126 false positives corrected, 87 are now excluded and 39 are flagged for review. The distinction matters because flagged posts don’t contribute to the count. I’ll include that breakdown and the remaining 16 errors in the results, along with a check that leaves out the two longest discussions.
````

## 388. Command · completed · exit 0

````text
find data/validation/unseen_100 -type f ! -path '*/revised/*' -exec shasum -a 256 {} + | sort; shasum -a 256 data/analysis/first_200/{report_counts,classified_comments,analysis_dataset}.csv
````

## 389. Command · completed · exit 0

````text
cat data/validation/unseen_100/revised/error_changes.csv; ls -lh data/validation/unseen_100/revised; git diff --check
````

## 390. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
print([(r['record_no'],r['line'],r['clean_text'][:50]) for r in new if r['record_no'] in ['2877','2880'] or 's/Cound/' in r['clean_text']])
print([(r['change_number'],r['source'],r['record_no'],r['manual_category']) for r in new if r['source']=='message' and r['decision']=='included'])
PY
````

## 391. File edit · completed

````text
add $PROJECT/data/validation/unseen_100/revised/findings.md
````

## 392. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv, json, hashlib, random, collections, re, sys, datetime
from collections import Counter, defaultdict
base=Path("data/validation/unseen_100")
def read(p):
 with p.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def save(p,rows):
 with p.open("x",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]))
  w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out=base/'baseline'
csv.field_size_limit(32*1024*1024)
allrows=read(out/'comparison.csv')
fp=read(out/'false_positives.csv')
rr=read(out/'reports.csv')

revised=base/'revised'
new=read(revised/'comparison.csv')
from validate_comments import verify_sample,digest,key
meta,sample = verify_sample(base,Path('data'))
assert digest(Path('classify_comments.py'))==(revised/'classifier_sha256.txt').read_text().strip()
print(len(sample),len(new))
print('uploads', [r["patch_set"] for r in new if r['change_number']=='1000897' and r['author_id']=='39212' and r['classifier_category']=='system' and 'Uploaded patch set' in r['raw_text']])
print([(r['record_no'],r['decision'],r['line'],r['patch_set'],r['change_number']) for r in new if r['record_no'] in ('2580','2584','2588','748','752','716','740')])
print(Counter((r['change_number'],r['manual_category']) for r in fp if r['manual_category'] in ('CI report','rerun')))
print('Uncertain',len(read(revised/"uncertain.csv")),'FP',len(read(revised/"false_positives.csv")),'FN',len(read(revised/"false_negatives.csv")))
assert {key(r) for r in new if r['outcome']=='TP'}=={key(r) for r in allrows if r['outcome']=='TP'}
assert {key(r) for r in new if r['outcome']=='FP'}<{key(r) for r in allrows if r['outcome']=='FP'}
print('Flags on residual errors',sum(r["boundary_case"]=="1" for r in new if r["outcome"]=="FP"))
PY
````

## 393. Command · completed · exit 0

````text
find data/validation/unseen_100 -type f ! -path '*/revised/*' -exec shasum -a 256 {} + | sort; shasum -a 256 data/analysis/first_200/{report_counts,classified_comments,analysis_dataset}.csv
````

## 394. Command · completed · exit 0

````text
git diff --check; git status --short; ls -lh data/validation/unseen_100/revised/findings.md
````

## 395. Assistant reply

````text
The revised classifier improved precision from **64.05% to 94.05%**, while retaining all 253 manually identified review comments.

I reran the validation against the same 100 reports and 3,018 frozen labels. The original validation results and earlier analyses remain untouched.

## 1. Before and after

| Metric | Original | Revised |
|---|---:|---:|
| True positives | 253 | 253 |
| False positives | 142 | **16** |
| False negatives | 0 | **0** |
| Precision | 64.05% | **94.05%** |
| Recall | 100% | **100%** |
| F1 score | 78.09% | **96.93%** |
| Uncertain records | 213 | 97 |
| Reports with correct review counts | 81/100 | 91/100 |

Of the 126 false positives corrected, 87 are now explicitly excluded and 39 are flagged as uncertain for manual inspection.

## 2. What improved

| Error category | Before | Remaining |
|---|---:|---:|
| Implementation-side replies | 50 | 0 |
| Review coordination | 33 | 8 |
| CI commands | 20 | 1 |
| Automated build notifications | 18 | 0 |
| Summaries | 10 | 6 |
| Acknowledgements | 9 | 1 |
| Duplicate posts | 2 | 0 |
| **Total** | **142** | **16** |

### CI commands and build notifications

On [971174](https://review.opendev.org/c/openstack/cinder/+/971174), the classifier now excludes commands such as `Run-NetApp-ASAr2 CI` and recognizes structured build notifications using their content.

It still counts the human reviewer who investigated a cleanup failure and suggested increasing the SVM deletion timeout.

No new contributor names or account IDs were hardcoded.

### Contributors taking over implementation

For [1000897](https://review.opendev.org/c/starlingx/ansible-playbooks/+/1000897), the contributor who uploaded patch sets 18–31 had previously provided five genuine review comments.

All five are retained, including the IPv6 and quorum concerns.

Later responses are evaluated using the upload history, timestamps, reply context and wording.

| Example | Revised decision |
|---|---|
| “These are the IPv4 unit addresses only. On an IPv6-primary system these vars are empty…” | Included |
| “Done. Removed the Co-Authored-By line.” | Excluded |
| “SX DX migration subcloud tested and it is working.” | Uncertain |

The report's count dropped from **108 to 51**, against a manual reference of 50.

### Duplicates and summaries

On 971174, the original multi-point review was retained and two reformatted reposts were flagged.

The new check requires matching authors, patch sets, posting context and normalized content within five minutes. It applies to general posts of at least 40 words.

Three identical `s/Cound/Could` corrections on different lines were correctly retained as separate comments.

## 3. What we're still getting wrong

Some examples from the remaining 16 false positives are below.

| Report | Comment | Manual classification |
|---|---|---|
| [1016451](https://review.opendev.org/c/openstack/service-types-authority/+/1016451) | “thanks, this is good information to have” | Acknowledgement |
| [1015791](https://review.opendev.org/c/openstack/releases/+/1015791) | “-1 for now, trying to land a couple more patches” | Coordination |
| [971174](https://review.opendev.org/c/openstack/cinder/+/971174) | “Minor issue noted inline; otherwise code and tests LGTM.” | Summary |
| [1013344](https://review.opendev.org/c/openstack/tap-as-a-service/+/1013344) | `recheck` followed by a speculative comment about branching | CI command |

Fourteen of the remaining 16 errors were already marked as boundary cases during manual validation. I've left these broader patterns alone because more aggressive exclusions could suppress genuine feedback.

## 4. Tests and saved results

Added 14 regression tests. **All 56 tests pass.** I also checked the original 200 reports in memory, and the same 137 review comments remain included.

- [Updated classifier](./classify_comments.py)
- [New regression tests](./test_classifier_context.py)
- [Detailed validation findings](./data/validation/unseen_100/revised/findings.md)
- [Before-and-after metrics](./data/validation/unseen_100/revised/before_after.csv)
- [Individual classification changes](./data/validation/unseen_100/revised/decision_changes.csv)
- [Remaining false positives](./data/validation/unseen_100/revised/false_positives.csv)
- [Uncertain records](./data/validation/unseen_100/revised/uncertain.csv)

## 5. How much confidence should we have?

Excluding the two largest discussions, precision still improved from **76.42% to 91.26%** across the remaining 98 reports.

That's encouraging. However, these 100 reports have now informed classifier development, so the revised scores are development results.

I'd freeze the rules here and use a completely unseen random sample for the final evaluation once downloading finishes. That sample remains untouched.
````

## 396. Prompt

````text
Looks like the full download is complete now. The improvement in precision is quite promising but since we used those same reports to refine our rules lets do one final validation

Freeze the classifier as it is and randomly select another 100 reports from the complete dataset excluding the original 200 and the previous 100 validation reports. Use a different fixed random seed this time

Follow the same validation procedure as before. Assess the raw discussions and save the reference labels before running the classifier on them

Calculate precision, recall, F1 score and the confusion matrix. Also check how accurate the counts are at the individual report level and show me any remaining misclassifications

Keep these results separate from the previous validation and make sure the whole evaluation is reproducible. Be transparent that the reference labels are AI assisted

Don't make any further changes to the classifier yet or run the full analysis. Lets see how well it generalizes first
````

## 397. Assistant update

````text
I’ll verify the download, freeze the classifier, and draw a new sample after excluding all 300 previously used reports. I’ll save and checksum the AI-assisted reference labels before running the classifier on the new sample.
````

## 398. Command · completed · exit 0

````text
pwd; git status --short; ls -lh; ls -l data | grep -v json | head -30; ls -la data/validation; cat data/validation/unseen_100/rubric.md; cat validate_comments.py
````

## 399. Command · completed · exit 0

````text
tail -4 data/download.log; head -2 data/closed_changes_2026_11.csv; head -2 data/validation/unseen_100/sample.csv; head -1 data/validation/unseen_100/{raw_records,manual_reference}.csv; head -10 data/validation/unseen_100/snapshot.json; shasum -a 256 classify_comments.py; cat data/validation/unseen_100/revised/classifier_sha256.txt; .venv/bin/python --version; cat .gitignore
````

## 400. Command · completed · exit 0

````text
find data/validation/unseen_100 data/analysis -type f -exec shasum -a 256 {} + | sort; shasum -a 256 classify_comments.py validate_comments.py data/closed_changes_2026_11.csv
````

## 401. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,hashlib,shutil,datetime
from pathlib import Path
b=Path('data/validation/final_100')
b.mkdir()
(b/'frozen').mkdir()
for name in ['classify_comments.py','validate_comments.py']:
 shutil.copyfile(name,b/'frozen'/name)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(b/'frozen/classify_comments.py')==Path('data/validation/unseen_100/revised/classifier_sha256.txt').read_text().strip()
d=dict(frozen_utc=datetime.datetime.now(datetime.UTC).isoformat(),classifier_sha256=sha(b/'frozen/classify_comments.py'),evaluator_sha256=sha(b/'frozen/validate_comments.py'),seed=20261228,sample_size=100)
(b/'freeze.json').write_text(json.dumps(d,indent=2)+'\n')
print(d)
PY
````

## 402. File edit · completed

````text
add $PROJECT/final_validation.py
````

## 403. Command · completed · exit 0

````text
.venv/bin/python final_validation.py prepare
````

## 404. Assistant update

````text
All 4,202 downloads passed the completeness checks. After excluding the earlier 300 reports, I drew 100 from the remaining 3,902 using seed `20261228`. The sample contains 2,561 raw posts. The classifier and scoring code are frozen, and neither has been run on this sample.
````

## 405. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
print(Counter(r['status'] for r in sample),Counter(r['source'] for r in raw))
print(Counter((r['source'],owner(r),r['tag']) for r in raw))
print('Top nonowners')
for a,total in Counter(r['author_id'] for r in raw if not owner(r)).most_common():
 rs=[r for r in raw if r['author_id']==a and not owner(r)]
 if total>=5 or any(any(t in (r['author_name']+' '+r['display_name']+' '+r['username']).lower() for t in ('bot','ci','zuul','agent','build','robot')) for r in rs):
  print(a,total,rs[0]['author_name'],rs[0]['display_name'],rs[0]['author_tags'], flat(rs[0])[:62])
print('multiple uploaders')
for n in subjects:
 others=[(r['record_no'],r['author_id'],r['patch_set']) for r in raw if r['change_number']==n and not owner(r) and ('newPatch' in r['tag'] or 'Uploaded patch' in r['text'][:30])]
 if others:print(n,others[:40])
PY
````

## 406. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
print('Auto tags excluding Gerrit',Counter((r['author_id'],r['author_name']) for r in raw if r['tag'] and not 'gerrit:' in r['tag']))
print("zero authors",Counter(r['tag'] for r in raw if not r['author_id']))
print("declared accounts", Counter((r['author_name'],r['display_name'],r['author_tags']) for r in raw if 'agent' in r['display_name'] or r['author_tags']))
print('Remaining first lines')
lines=Counter(flat(r)[:92] for r in raw if not owner(r) and not r['tag'] and r['source']=='message' and r['author_id'] not in ['22348','38903'])
for text,n in lines.most_common():
 if re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',text):continue
 print(n,text)
print('nonowner replies as uploads')
for r in raw:
 if (r['change_number']=='940798' and r['author_id']=='15334' or r['change_number']=='1012822' and r['author_id']=='39606'): print(r['record_no'],r['timestamp_utc'],r['patch_set'],flat(r)[:180])
PY
````

## 407. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

print(Counter(obvious(r) for r in raw))
print(Counter((r['author_id'],r['author_name']) for r in raw if obvious(r)=='ci' and r['source']=='comment'))
print(Counter(r['change_number'] for r in candidates.values()))
show(1,500,450)
PY
````

## 408. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i in (18,19,20,25,64,81,150,184,375,376,379,381,385,386,476,484,486,490):
 r=by[i];print(i,r['file'][-55:],r['line'],r['timestamp_utc'][:19],r['parent'],r['reply'],r['text'][:130])
show(501,1100,300)
PY
````

## 409. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i in (571,592,697,699,863,994,1063,1094):
 r=by[i];print(i,r['file'],r['line'],r['text'])
for i,r in by.items():
 if r['change_number']==by[1094]['change_number'] and not obvious(r) in ['ci']:print(i,r['author_name'],r['owner_id'],r['author_id'],flat(r)[:140])
print('citags',Counter((r['author_id'],r['author_name'],r['display_name']) for r in raw if obvious(r)=='ci'))
print('duplicates (raw exact)')
for t,count in Counter(flat(r) for r in candidates.values()).most_common():
 if count>1:print([i for i,r in candidates.items() if flat(r)==t],t[:100])
PY
````

## 410. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

show(1101,1620,310)
PY
````

## 411. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i,r in by.items():
 if r["change_number"] in ("1016323","1014167") and obvious(r) not in ['ci','notice','event','vote','agent']:
  print(i,r["file"],r["author_name"],r["timestamp_utc"],flat(r)[:380])
print(by[1532]['text'])
show(1621,1780,305)
PY
````

## 412. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i in [1639,1647,1650,1651,1682,1711,1708]:print(i,by[i]['file'],flat(by[i])[:1100])
for i in (1655,1657,1718,1720,1722,1724,1726,1728,1730,1733,1734,1737,1753,1755,1757,1759):
 r=by[i];print(i,r['file'][-35:],r['line'],r['reply'],r['timestamp_utc'][:16])
show(1781,2200,350)
PY
````

## 413. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

print(by[1864]["text"][:1700]);print(by[1864]["display_name"],by[1864]["author_name"],by[1842]["author_name"],by[1842]["display_name"])
show(2201,2600,350)
PY
````

## 414. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i in [992,994,1094,1329,1389,1390,1393,1394,1416,1645,1650,2062,2266,2276,2295,2298,2300,2419,2421,2426,2427,2438,2452]:
 r=by[i];print(i,r["file"][-26:],r["line"],r["author_name"], flat(r)[:90])
 for j,s in by.items():
  if s['record_id']==r['reply'] or s['record_id']==r["parent"] or s['reply']==r['record_id'] or (s['parent'] and s['parent']==r['parent'] and i!=j and s["file"]!="/PATCHSET_LEVEL" and i not in [1645,1650]): print(" ",j,flat(s)[:110])
print(by[1864]["text"][-600:])
PY
````

## 415. Assistant update

````text
I’ve reviewed the 343 posts that needed individual judgment after grouping clear owner posts, system events, CI output, votes and count notices. I’m checking the borderline calls against their threads, including repeated wording on different files, summaries with new findings, and a reviewer who later uploaded three revisions.
````

## 416. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

print(Counter(re.sub(r'Patch Set \d+: *','',flat(r)) for r in raw if obvious(r)=='vote'))
print(Counter(re.sub(r'Patch Set \d+: *','',flat(r)).split(' (')[0] if ' (' in re.sub(r'Patch Set \d+: *','',flat(r)) else "(count)" for r in raw if obvious(r)=='notice'))
for r in raw:
 if (not owner(r) and 'gerrit:abandon' in r['tag']) or (obvious(r)=='ci' and r['source']=='comment'):print(r['record_no'],r['author_name'],flat(r)[:170])
print("sampled CI status starts")
for uid in set(r['author_id'] for r in raw if obvious(r)=='ci'):
 print(uid,Counter(re.sub(r'^Patch Set \d+: *','',flat(r))[:14] for r in raw if r['author_id']==uid and obvious(r)=='ci').most_common(8))
print("distinct authors in labeled automated accounts",Counter((r['author_id'],r['display_name']) for r in raw if obvious(r)=='agent'))
for i in [1711,1682,2266,2295,2438,2452]:
 r=by[i];print(i)
 for j,s in by.items():
  if r['change_number']==s['change_number'] and r['file']==s['file'] and r['line']==s['line'] and s['source']=='comment':print(' ',j,s['patch_set'],flat(s)[:220])
PY
````

## 417. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

for i in [2413,2414,2421,2435,2436,2443,2446,2453,2454,275,1393]:
 r=by[i];print(i,r['file'],r['author_name'],r['text'][:540])
for i,r in by.items():
 if r['change_number']==by[1390]['change_number'] and obvious(r)=='ci' and 'failed' in flat(r).lower():
  print(i,' '.join(re.findall(r'- ([^ ]+) [^ ]+ : (?:FAILURE|TIMED_OUT)',flat(r)))[:120])
PY
````

## 418. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

rules={}
for line in "# record numbers are local to this frozen raw export\nack|16 26 185 186 273 376 378 383 388 391 396 572 791 827|Expression of agreement, thanks or resolution with no new finding.\nsummary*|18|High-level approval and restatement of the Nova pattern addressed in detail in 19 and 20.\nreview|19 20 23 25|Technical explanation, question or evidence about versioned objects and RPC compatibility.\nreview|21 27|Reviewer conveys a specific serialization issue from an AI-assisted audit.\nreview*|52 53 54|Concrete request or rationale for restructuring the change and its dependencies.\nsummary*|64|Lists resolved items and points to the duplicated helper finding in 81 in the same submission.\nreview|69-81|Separate findings and requested changes on Calico setup, tests, resources or duplicate helpers.\nreview|106|Explains why a competing namespace cleanup fix could make the proposed change redundant.\nrerun*|150|Retry and fast-approval logistics for a cherry-pick without a new technical finding.\ncoordination|160 333 1047|Routine expedited approval of a generated change.\nrerun|161 384 518 647 648 662 974|Request to restart testing, possibly naming a job or environment.\ncoordination|181 182|Review introduction or deferral to allow other reviews.\ncoordination*|184|Defers merging and alludes to an earlier meeting without a specific evaluation.\nreview|187 189 191 193|Technical suggestion about ranges, fallback behavior or concurrency.\ncoordination*|204|States who backported the patch without reviewing the backport.\nreview|219 230|Challenges the need or rationale for this change.\nreview|271 274 278 279|Test design, naming or an alternative implementation with trade-offs.\nreview|375 377 387 389 390 392 394 395|Concrete commit correction, API behavior, edge case or technical answer in the image discussion.\nsummary*|379|Vote points back to the simultaneous commit-message request in 375.\ncoordination*|381|Asks the group to reach agreement on a naming question already raised in 390 without giving a position.\nack*|385|Approves from the Nova perspective without elaborating on correctness.\nimplementer*|386|Uploader of patch sets 9 through 11 reports fixing a test just after uploading patch set 11.\nreview|464 466 472 474 475 478 480 482 488 490|Versioning, upgrade support, test, cleanup or content change requested.\nreview*|468 470|Concrete request to correct missing tracking references in the commit.\ncoordination*|476|Clears a merge hold based on branch timing without a new finding.\nreview*|484 486|Applies the previously described downgrade to another specific template file.\nreview|567 568|Verifies new tests or evaluates regression coverage.\ncoordination|569|Restoring a vote.\nack*|571 575|Appreciation of a feature or explanation without a finding or proposed change.\nreview|573|Checks the impact of translation on additional name fields.\nreview|590 594 595 598 599 601 603 605 606 607 609|Concrete test, documentation, dependency or service behavior point.\nreview*|592|Terse wording correction on line 7 of the commit message.\nreview*|697|Applies the same race finding to a separate line.\nreview|699|Describes a race and provides a reproducer.\nreview|787 795 797 799 802 804 806|Reviews authentication, deployment or error handling, including technical follow-ups.\nreview|826|Asks about missing documentation required by the governance change.\nreview*|863|Checks the nomination against concrete membership and eligibility requirements.\ncoordination|928|Invitation to review only.\nreview|972 975 977|Incomplete test plan or technical issue with the selection logic.\nreview*|994|Points to an alternative change addressing the same CI voting problem.\nreview|1015 1016 1019 1021|Naming, extensibility reasoning or a proposed edit to firmware handling.\nreview|1063|Independent assessment of setup, coverage and the CI failure beyond the linked findings.\nreview|1070 1074 1076 1078 1079 1080 1082 1083 1085|Specific coverage, readiness, duration or maintainability issue.\ncoordination*|1075|Says resolution is deferred without a technical reason.\nreview|1093|Questions the need for a branch-specific change after regression testing.\nimplementer*|1094|Speaks for the submitting team about why it created the branch change and will abandon it. Role inferred from the reply.\nreview|1137|Specific commit wording correction about runtime imports.\nack|1164 1797 1806 1814 2325 2326 2428 2455|Approval, appreciation or social reaction without technical feedback.\nreview*|1178|Checks concrete eligibility criteria for the nomination.\ncoordination*|1179|Calls for additional approvals under the late submission procedure.\ncoordination|1209|Expedited approval of a generated patch.\nrerun|1302 1391 1392 2184 2473-2477|CI command or retry with brief operational context.\ncoordination*|1329|Encourages landing the work to advance a project goal.\nreview*|1389 1394|Links fixes for the specific Ironic, Magnum and Watcher failures reported together in 1372.\nreview*|1390|Retry accompanied by a specific hypothesis about locking based on the test run.\nreview|1393|Identifies a particular upstream patch as a possible cause of failures.\nreview|1414 1492|Requests a precise test confirmation or points out a mismatch in documentation.\ncoordination*|1416|Reports a published image tag without evaluating it.\nreview|1532|Adds independent reasoning about other diskfile paths and replication beyond the two inline comments.\nreview|1621 1624 1626 1628 1632 1634 1635 1637|Defaults, auditor behavior, explanation of risk, sample configuration or possible alternative.\nreview*|1630|Identifies a different passage as incorrect by referring to the other findings.\nreview|1639 1641 1647|Reports a test outcome, proposes consolidating tests or detects a regression between revisions.\nsummary|1640 1642|Only announces or directs attention to inline feedback.\ncoordination|1643|Vote transmission issue only.\nsummary*|1645|Summarizes commit and dead-code feedback in the same submission.\nreview*|1650|Goes beyond the inline comments with the operational recovery approach and its rationale.\nreview|1651|Explains a design trade-off and asks for a release note about changed defaults.\nsummary*|1652 1653|Refers to remaining issues in the accompanying feedback without identifying a new point.\nack|1654 1662 1668 1693 1711 1717 1719 1723 1727 1732 1736 1739 2416|Approval, thanks or resolution without an independent finding.\nreview|1655 1657 1659 1661 1663 1666 1669 1672 1675 1677 1679|Specific finding or proposal on logging, exception handling, a config section or a distinct sample file.\nack*|1682|Rhetorical reaction to a fix that has already been made.\nreview|1683 1684 1685 1687 1689 1691 1695 1697 1700 1702 1704 1706|Technical question, exception-handling concern, error reporting, configuration or code design.\nreview*|1708 1714|Points out missing parameter documentation at a distinct location before offering to help edit it.\nreview|1710 1716|Requests commit context or identifies an error path.\nreview|1718 1722 1726 1730 1734|Same unused-code issue raised on five different files.\nreview*|1720 1724 1728 1733 1737|Later follow-up on each file that dead code returned after apparent resolution.\nreview|1738 1741 1743 1745 1746 1747 1748 1750 1751 1753 1755 1757 1759 1761|Probe or unit-test review, including distinct account and container test sites.\nreview|1782 1784 1786 1787|Requests additional verification in specific deployment scenarios.\nci|1842 1858 1876 1886|Repeated HPE storage build template with job outcomes, durations and logs under a personal display name.\nreview*|1864|Independent vendor coverage check and CI diagnosis beyond the two summarized inline issues.\nreview|1893 1897 1899 1915|Version guard, config validation, unused code or duplicate function concern.\nreview|2050 2052 2054 2056 2058 2060 2063 2064 2066 2068 2070 2072 2074 2076 2079|Specific compatibility, documentation, packaging, testing or configuration point.\nreview*|2062|Reports that a specific separate change addresses earlier technical concerns.\nreview|2090|Evaluates versioning and reports test log checks.\nreview|2134 2136 2138 2140 2185|Commit provenance, redundant changes, package version or resource cost.\nreview|2260 2262 2265 2266 2268 2272 2273 2278 2280 2282 2284 2286 2288 2290 2292 2294 2298 2300|Commit edit, test gap, portability or implementation finding, including exits at different lines.\nreview*|2276|Conditions signoff on a specific DX ISO installation test, which the author then reports.\ncoordination*|2295|Reminder asking for a response to an existing concern without new analysis.\nreview|2413 2414 2417 2418|Evaluates a design option or changes a recommendation with a technical reason.\nreview*|2419|Corrects a prior suggestion with evidence that the functionality is in a related patch.\nsummary*|2421|Restates the preferred allocation option and interface simplification raised in 2413 and 2435.\nreview|2425|Independent local testing of allocation types on migration and revert.\nsummary*|2426 2427|Introduces the accompanying inline review without giving another concrete finding.\nreview|2430 2433 2434 2435|Technical justification for allocation types or handling an API edge case.\nreview*|2438|Answers the specific question about choosing between two placeholder values.\nreview|2439 2441 2443 2446 2447 2451|Specific recommendation or concern about test scope, complexity or style.\nack|2449 2450|Short expression of approval without a substantive point.\nreview*|2452|Asks for removal of the test in the surrounding thread, which the owner then removes.\nreview|2548 2550 2551 2552 2554 2556 2558 2560|Questions or suggestions about startup ordering, mount propagation, configuration or deployment safety.".splitlines():
 if not line or line.startswith('#'): continue
 kind,s,why=line.split('|')
 for val in s.split():
  left,right=map(int,(val.split('-')[0],val.split('-')[-1]))
  for i in range(left,right+1):
   assert i not in rules, i
   rules[i]=(kind.rstrip('*'),int(kind.endswith('*')),why)
print('unlabeled',candidates.keys()-rules.keys(),'redundant',rules.keys()-candidates.keys(),Counter(v[0] for v in rules.values()))
for i in [1389,1394,2446,2444,2445,2268,2060,1653]:
 r=by[i];print(i,r['file'],flat(r)[:110])
 for j,s in by.items():
  if r['reply']==s['record_id'] or any((s['reply']==r['record_id'],s['record_id']==r['parent'])):print(j,flat(s)[:135])
PY
````

## 419. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())

def obvious(r):
 if r['tag'].startswith('autogenerated:gerrit:'):return 'event'
 if owner(r):return 'owner'
 if 'agent]' in r['display_name']:return 'agent'
 if r['author_id'] in "22348 14384 9845 15670 25243 18120 12017 9008 28006 34420 32912 33746 34853 39082 21884 37792 39323 38352 21863 34318 38657".split():return 'ci'
 if r['source']=='message' and re.fullmatch(r'Patch Set \d+:(?: (?:[\w.-]+[+-]\d+|-[\w-]+))*?(?: \(\d+ comments?\))?',flat(r)):
  return 'notice' if 'comment' in r['text'] else 'vote'
candidates={i:r for i,r in by.items() if not obvious(r)}
def show(start=1,end=3000,length=250,which=candidates):
 last=None
 for i,r in which.items():
  if not start<=i<=end:continue
  if r['change_number']!=last:
   last=r['change_number']
   print('---',last,subjects[last][:95])
  t=flat(r)
  print(i,str(r["author_id"])+'/'+r['patch_set']+("m" if r['source']=='message' else "r" if r["reply"] else "g" if r['file']=='/PATCHSET_LEVEL' else "i"), t[:length]+('···' if len(t)>length else ''))

rules={}
for line in "# record numbers are local to this frozen raw export\nack|16 26 185 186 273 376 378 383 388 391 396 572 791 827|Expression of agreement, thanks or resolution with no new finding.\nsummary*|18|High-level approval and restatement of the Nova pattern addressed in detail in 19 and 20.\nreview|19 20 23 25|Technical explanation, question or evidence about versioned objects and RPC compatibility.\nreview|21 27|Reviewer conveys a specific serialization issue from an AI-assisted audit.\nreview*|52 53 54|Concrete request or rationale for restructuring the change and its dependencies.\nsummary*|64|Lists resolved items and points to the duplicated helper finding in 81 in the same submission.\nreview|69-81|Separate findings and requested changes on Calico setup, tests, resources or duplicate helpers.\nreview|106|Explains why a competing namespace cleanup fix could make the proposed change redundant.\nrerun*|150|Retry and fast-approval logistics for a cherry-pick without a new technical finding.\ncoordination|160 333 1047|Routine expedited approval of a generated change.\nrerun|161 384 518 647 648 662 974|Request to restart testing, possibly naming a job or environment.\ncoordination|181 182|Review introduction or deferral to allow other reviews.\ncoordination*|184|Defers merging and alludes to an earlier meeting without a specific evaluation.\nreview|187 189 191 193|Technical suggestion about ranges, fallback behavior or concurrency.\ncoordination*|204|States who backported the patch without reviewing the backport.\nreview|219 230|Challenges the need or rationale for this change.\nreview|271 274 278 279|Test design, naming or an alternative implementation with trade-offs.\nreview|375 377 387 389 390 392 394 395|Concrete commit correction, API behavior, edge case or technical answer in the image discussion.\nsummary*|379|Vote points back to the simultaneous commit-message request in 375.\ncoordination*|381|Asks the group to reach agreement on a naming question already raised in 390 without giving a position.\nack*|385|Approves from the Nova perspective without elaborating on correctness.\nimplementer*|386|Uploader of patch sets 9 through 11 reports fixing a test just after uploading patch set 11.\nreview|464 466 472 474 475 478 480 482 488 490|Versioning, upgrade support, test, cleanup or content change requested.\nreview*|468 470|Concrete request to correct missing tracking references in the commit.\ncoordination*|476|Clears a merge hold based on branch timing without a new finding.\nreview*|484 486|Applies the previously described downgrade to another specific template file.\nreview|567 568|Verifies new tests or evaluates regression coverage.\ncoordination|569|Restoring a vote.\nack*|571 575|Appreciation of a feature or explanation without a finding or proposed change.\nreview|573|Checks the impact of translation on additional name fields.\nreview|590 594 595 598 599 601 603 605 606 607 609|Concrete test, documentation, dependency or service behavior point.\nreview*|592|Terse wording correction on line 7 of the commit message.\nreview*|697|Applies the same race finding to a separate line.\nreview|699|Describes a race and provides a reproducer.\nreview|787 795 797 799 802 804 806|Reviews authentication, deployment or error handling, including technical follow-ups.\nreview|826|Asks about missing documentation required by the governance change.\nreview*|863|Checks the nomination against concrete membership and eligibility requirements.\ncoordination|928|Invitation to review only.\nreview|972 975 977|Incomplete test plan or technical issue with the selection logic.\nreview*|994|Points to an alternative change addressing the same CI voting problem.\nreview|1015 1016 1019 1021|Naming, extensibility reasoning or a proposed edit to firmware handling.\nreview|1063|Independent assessment of setup, coverage and the CI failure beyond the linked findings.\nreview|1070 1074 1076 1078 1079 1080 1082 1083 1085|Specific coverage, readiness, duration or maintainability issue.\ncoordination*|1075|Says resolution is deferred without a technical reason.\nreview|1093|Questions the need for a branch-specific change after regression testing.\nimplementer*|1094|Speaks for the submitting team about why it created the branch change and will abandon it. Role inferred from the reply.\nreview|1137|Specific commit wording correction about runtime imports.\nack|1164 1797 1806 1814 2325 2326 2428 2455|Approval, appreciation or social reaction without technical feedback.\nreview*|1178|Checks concrete eligibility criteria for the nomination.\ncoordination*|1179|Calls for additional approvals under the late submission procedure.\ncoordination|1209|Expedited approval of a generated patch.\nrerun|1302 1391 1392 2184 2473-2477|CI command or retry with brief operational context.\ncoordination*|1329|Encourages landing the work to advance a project goal.\nreview*|1389 1394|Links fixes for the specific Ironic, Magnum and Watcher failures reported together in 1372.\nreview*|1390|Retry accompanied by a specific hypothesis about locking based on the test run.\nreview|1393|Identifies a particular upstream patch as a possible cause of failures.\nreview|1414 1492|Requests a precise test confirmation or points out a mismatch in documentation.\ncoordination*|1416|Reports a published image tag without evaluating it.\nreview|1532|Adds independent reasoning about other diskfile paths and replication beyond the two inline comments.\nreview|1621 1624 1626 1628 1632 1634 1635 1637|Defaults, auditor behavior, explanation of risk, sample configuration or possible alternative.\nreview*|1630|Identifies a different passage as incorrect by referring to the other findings.\nreview|1639 1641 1647|Reports a test outcome, proposes consolidating tests or detects a regression between revisions.\nsummary|1640 1642|Only announces or directs attention to inline feedback.\ncoordination|1643|Vote transmission issue only.\nsummary*|1645|Summarizes commit and dead-code feedback in the same submission.\nreview*|1650|Goes beyond the inline comments with the operational recovery approach and its rationale.\nreview|1651|Explains a design trade-off and asks for a release note about changed defaults.\nsummary*|1652 1653|Refers to remaining issues in the accompanying feedback without identifying a new point.\nack|1654 1662 1668 1693 1711 1717 1719 1723 1727 1732 1736 1739 2416|Approval, thanks or resolution without an independent finding.\nreview|1655 1657 1659 1661 1663 1666 1669 1672 1675 1677 1679|Specific finding or proposal on logging, exception handling, a config section or a distinct sample file.\nack*|1682|Rhetorical reaction to a fix that has already been made.\nreview|1683 1684 1685 1687 1689 1691 1695 1697 1700 1702 1704 1706|Technical question, exception-handling concern, error reporting, configuration or code design.\nreview*|1708 1714|Points out missing parameter documentation at a distinct location before offering to help edit it.\nreview|1710 1716|Requests commit context or identifies an error path.\nreview|1718 1722 1726 1730 1734|Same unused-code issue raised on five different files.\nreview*|1720 1724 1728 1733 1737|Later follow-up on each file that dead code returned after apparent resolution.\nreview|1738 1741 1743 1745 1746 1747 1748 1750 1751 1753 1755 1757 1759 1761|Probe or unit-test review, including distinct account and container test sites.\nreview|1782 1784 1786 1787|Requests additional verification in specific deployment scenarios.\nci|1842 1858 1876 1886|Repeated HPE storage build template with job outcomes, durations and logs under a personal display name.\nreview*|1864|Independent vendor coverage check and CI diagnosis beyond the two summarized inline issues.\nreview|1893 1897 1899 1915|Version guard, config validation, unused code or duplicate function concern.\nreview|2050 2052 2054 2056 2058 2060 2063 2064 2066 2068 2070 2072 2074 2076 2079|Specific compatibility, documentation, packaging, testing or configuration point.\nreview*|2062|Reports that a specific separate change addresses earlier technical concerns.\nreview|2090|Evaluates versioning and reports test log checks.\nreview|2134 2136 2138 2140 2185|Commit provenance, redundant changes, package version or resource cost.\nreview|2260 2262 2265 2266 2268 2272 2273 2278 2280 2282 2284 2286 2288 2290 2292 2294 2298 2300|Commit edit, test gap, portability or implementation finding, including exits at different lines.\nreview*|2276|Conditions signoff on a specific DX ISO installation test, which the author then reports.\ncoordination*|2295|Reminder asking for a response to an existing concern without new analysis.\nreview|2413 2414 2417 2418|Evaluates a design option or changes a recommendation with a technical reason.\nreview*|2419|Corrects a prior suggestion with evidence that the functionality is in a related patch.\nsummary*|2421|Restates the preferred allocation option and interface simplification raised in 2413 and 2435.\nreview|2425|Independent local testing of allocation types on migration and revert.\nsummary*|2426 2427|Introduces the accompanying inline review without giving another concrete finding.\nreview|2430 2433 2434 2435|Technical justification for allocation types or handling an API edge case.\nreview*|2438|Answers the specific question about choosing between two placeholder values.\nreview|2439 2441 2443 2446 2447 2451|Specific recommendation or concern about test scope, complexity or style.\nack|2449 2450|Short expression of approval without a substantive point.\nreview*|2452|Asks for removal of the test in the surrounding thread, which the owner then removes.\nreview|2548 2550 2551 2552 2554 2556 2558 2560|Questions or suggestions about startup ordering, mount propagation, configuration or deployment safety.".splitlines():
 if not line or line.startswith('#'): continue
 kind,s,why=line.split('|')
 for val in s.split():
  left,right=map(int,(val.split('-')[0],val.split('-')[-1]))
  for i in range(left,right+1):
   assert i not in rules, i
   rules[i]=(kind.rstrip('*'),int(kind.endswith('*')),why)
from final_validation import write,LABEL_FIELDS
assert candidates.keys()==rules.keys()
group={
'event':("Gerrit event","Gerrit lifecycle or metadata event. Exclude the event as a unit, including any accompanying notes."),
'owner':("Change owner","Posted by the original change owner."),
'ci':("CI report","CI job, build or log notification, verified by account, tag or repeated output template."),
'agent':("Declared review agent","Explicit review-agent identification on the posting account."),
'notice':("Comment count","Only a Gerrit comment count, with optional votes. Published comments are adjudicated separately."),
'vote':("Vote","Only Gerrit labels, votes or vote removals."),
}
labels=[]
for i,r in by.items():
 if i in candidates:
  kind,flag,why=rules[i]
  name={'review':'review','ack':'acknowledgment','ci':'CI report'}.get(kind,kind)
 else:
  name,why=group[obvious(r)]
  flag=0
  if name=='CI report':
   if r['author_id']=='39082':why='Repeated HPE storage job template with status, build path, duration and log link under a personal display name.'
   elif r['source']=='comment':why='Automated inline output from '+r['author_name']+' tagged '+r['tag']+'.'
   elif r['tag']:why='Generated CI report tagged '+r['tag']+'.'
   else:why='Repeated vendor CI output or service job report from '+r['author_name']+'.'
  if name=='Gerrit event':why=r['tag']+' lifecycle or metadata record. The event is excluded as a unit.'
 labels.append({**{f:r[f] for f in LABEL_FIELDS},'manual':'include' if name=='review' else 'exclude','manual_category':name,'reason':why,'boundary_case':flag})
print(Counter((r['manual'],r['boundary_case']) for r in labels))
print(Counter(r['manual_category'] for r in labels))
print(Counter(r['change_number'] for r in labels if r['manual']=='include').most_common(7))
write(b/'manual_reference.csv',labels)

PY
````

## 420. File edit · completed

````text
add $PROJECT/data/validation/final_100/rubric.md
````

## 421. Command · completed · exit 0

````text
.venv/bin/python final_validation.py lock && cat data/validation/final_100/reference_lock.json; git status --short
````

## 422. Assistant update

````text
The AI-assisted reference is now locked. It identifies 250 review posts and flags 55 borderline decisions, all of which will stay in the main evaluation. I’ll run the frozen classifier now and check both individual errors and report totals, since a missed review and an extra count can cancel out.
````

## 423. Command · completed · exit 0

````text
.venv/bin/python final_validation.py score && cat data/validation/final_100/results/{metrics,report_metrics,confusion_matrix,report_confusion_matrix,error_patterns}.csv
````

## 424. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
out=b/'results'
comp=read(out/'comparison.csv')
err=read(out/'false_positives.csv')
reps=read(out/'reports.csv')
print('FPs')
for r in err:
 print(r['record_no'],r['change_number'],r['manual_category'],r['boundary_case'],r['classifier_reason'][:21],flat(by[int(r['record_no'])])[:120])
print('Reports')
for r in sorted(reps,key=lambda x:-int(x['FP'])):
 if int(r["FP"]):print(r['change_number'],r['project'],r['manual_count'],r['review_comment_count'],r['difference'])
print(Counter(r['difference'] for r in reps))
print(Counter((r['manual_category'], r['classifier_reason']) for r in comp if r['decision']=='uncertain'))
print('uncertain by case',Counter(r['manual_category'] for r in err if r['boundary_case']=='1'))
print('ref >0',Counter(r['status'] for r in reps if int(r['manual_count'])))
print('auto',Counter((r['manual_category'],r['decision']) for r in comp if r['manual_category'] in ('CI report','Declared review agent')))
PY
````

## 425. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
out=b/'results'
comp=read(out/'comparison.csv')
err=read(out/'false_positives.csv')
reps=read(out/'reports.csv')
print((out/'run.json').read_text()[:280]);print('sums',Counter((r['source'],r['manual_category']) for r in err))
print("boundary/report",len(set(r["change_number"] for r in err if r["boundary_case"]=="0")))
print("reference zero examples",[(r['change_number'],r['url']) for r in reps if int(r['manual_count'])==0 and int(r['review_comment_count'])!=0])
print("sample size MB",sum((Path('data')/(r['change_number']+'.json')).stat().st_size for r in reps)/10**6)
print("syntax locked", (b/'freeze.json').read_text())
PY
````

## 426. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
out=b/'results'
comp=read(out/'comparison.csv')
err=read(out/'false_positives.csv')
reps=read(out/'reports.csv')
def table_cell(s):
 return " ".join(s.split()).replace("|","&#124;").replace(chr(96),"'").replace("<","&lt;").replace(">","&gt;")
lines=["# Disagreements with the AI-assisted reference", "",
       "All 42 disagreements were extra inclusions. No labeled review was missed. The reference marked 25 of these decisions as borderline before scoring. The record numbers link each example to the raw export and frozen reference. Excerpts use the original wording with whitespace condensed.", "",
       "The [full error file](results/false_positives.csv) includes unabridged text, record IDs, classifier explanations and reference reasons. The [report table](results/reports.csv) includes all 100 reports.", "",
       "## Reports with a count difference", "",
       "| OpenDev report | Project | Reference | Counted | Extra | Raw record numbers |","|---|---|---:|---:|---:|---|"]
for r in sorted(reps,key=lambda x:(-int(x["difference"]),int(x["change_number"]))):
 n=r['change_number']
 if int(r["difference"])==0: continue
 ns=sorted(int(x['record_no']) for x in err if x['change_number']==n)
 lines.append(f"| [{n}]({r['url']}) | {r['project']} | {r['manual_count']} | {r['review_comment_count']} | +{r['difference']} | {', '.join(map(str,ns))} |")
for cat,title in [('acknowledgment','Acknowledgments and social replies'),('coordination','Review and merge coordination'),('summary','Summaries of other posts'),('rerun','CI rerun commands'),('implementer','Implementation-side replies')]:
 records=[x for x in err if x['manual_category']==cat]
 lines.extend(['',f"## {title} ({len(records)})",'', '| Record | Change | Borderline | Excerpt | Reference rationale |','|---:|---|---|---|---|'])
 for r in sorted(records,key=lambda x:int(x['record_no'])):
  t=table_cell(r['raw_text'])
  short=t if len(t)<=168 else t[:166].rsplit(" ",1)[0]+"…"
  flag='Yes' if r['boundary_case']=='1' else 'No'
  lines.append(f"| {r['record_no']} | [{r['change_number']}]({r['url']}) | {flag} | {short} | {table_cell(r['reason'])} |")
(b/'misclassifications.md').write_text('\n'.join(lines)+'\n')
print(len(lines))

PY
````

## 427. Assistant update

````text
The frozen classifier counted 292 reviews against 250 in the reference. All 42 disagreements were extra inclusions, spread across 21 reports. I’ll package the sample, labels, code and results together, then replay the evaluation from that package to verify it reproduces the scores.
````

## 428. File edit · completed

````text
add $PROJECT/data/validation/final_100/findings.md
````

## 429. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv,json,sys,collections,re
from pathlib import Path
from collections import Counter,defaultdict
b=Path("data/validation/final_100")
csv.field_size_limit(32*1024*1024)
def read(p):
 with p.open(encoding="utf-8-sig",newline="") as f:
  return list(csv.DictReader(f))
raw=read(b/"raw_records.csv")
by={int(r['record_no']):r for r in raw}
sample=read(b/"sample.csv")
subjects={r["change_number"]:r["project"]+" "+r["subject"] for r in sample}
def owner(r):return r['author_id']==r['owner_id']
def flat(r):return " ".join(r["text"].split())
out=b/'results'
comp=read(out/'comparison.csv')
err=read(out/'false_positives.csv')
reps=read(out/'reports.csv')
from pathlib import Path
import tempfile, subprocess, zipfile, hashlib
from final_validation import BASE, FROZEN, DATA, FIRST, PREVIOUS, MANIFEST, sha, raw_records, write, numbers, load
snapshot=load(b/'snapshot.json')
run=load(out/'run.json')
assert sha(b/'reference_lock.json')==run['reference_lock_sha256']
assert sha(Path('final_validation.py'))==run['runner_sha256']
assert sha(FROZEN/'classify_comments.py')==sha(Path('classify_comments.py'))==Path('data/validation/unseen_100/revised/classifier_sha256.txt').read_text().strip()
assert snapshot["frozen_utc"] < snapshot['snapshot_utc'] < load(b/'reference_lock.json')['reference_frozen_utc'] < run['started_utc']
assert len(set(numbers(sample)))==100 and not set(numbers(sample)) & set(numbers(read(FIRST))+numbers(read(PREVIOUS)))
assert len({(r['change_number'],r['source'],r['record_id']) for r in comp})==len(raw)==len(comp)
assert Counter((r['manual'],r['decision']=='included') for r in comp)=={('include',True):250,('exclude',False):2269,('exclude',True):42}
assert all(int(r['manual_count'])==sum(s['manual']=='include' for s in comp if s['change_number']==r['change_number']) and int(r['review_comment_count'])==sum(s['decision']=='included' for s in comp if s['change_number']==r['change_number']) for r in reps)
assert len(reps)==100
print(Counter((int(r['manual_count'])>0, int(r['difference'])) for r in reps))
bundle=DATA/'validation'/'final_100_replay.zip'
files=[Path('final_validation.py'),MANIFEST,FIRST,PREVIOUS,*[DATA/(n+'.json') for n in numbers(sample)]]
files.extend(sorted(p for p in b.rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.')))
readme="""# OpenDev final validation replay

Extract the archive and run the following command from its root using Python 3.15.2.

    python3 final_validation.py score --output-dir data/validation/final_100/replay

Only the Python standard library is required. The draw, frozen scoring code, all 100 selected JSON files and the AI-assisted reference labels are included. Only these 100 reports are scored. For any further runs specify a fresh output directory.

Read data/validation/final_100/findings.md for methods, results and limitations. See misclassifications.md in the same folder for the 42 disagreements. The unmodified original scores are in results/. The score phase recreates the sample from the manifest and two prior exclusion lists and verifies the archived inputs. It reuses the frozen reference labels. The full population JSON is unnecessary for replay and has been omitted.
"""
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 z.writestr('README.md',readme)
 for p in files:
  z.write(p,p.as_posix())
with tempfile.TemporaryDirectory() as tmp:
 temp=Path(tmp)
 with zipfile.ZipFile(bundle) as z:
  assert z.testzip() is None
  z.extractall(temp)
 assert len(list((temp/'data').glob('*.json')))==100
 write(temp/'raw_check.csv',raw_records(sample))
 assert sha(temp/'raw_check.csv')==sha(b/'raw_records.csv')
 p=subprocess.run([sys.executable, 'final_validation.py','score','--output-dir','replay'],cwd=temp,capture_output=True,text=True)
 print(p.returncode,p.stdout,p.stderr)
 assert p.returncode==0
 replay=load(temp/'replay'/'run.json')
 assert run['files']==replay['files']
 for name,fingerprint in run['files'].items():
  assert sha(out/name)==sha(temp/'replay'/name)==fingerprint
 print(len(run['files']),'byte-identical outputs, archive size',bundle.stat().st_size,'bytes',sha(bundle))

PY
````

## 430. Command · completed · exit 0

````text
find data/validation/unseen_100 data/analysis -type f -exec shasum -a 256 {} + | sort; shasum -a 256 classify_comments.py validate_comments.py data/closed_changes_2026_11.csv
````

## 431. Command · completed · exit 0

````text
git status --short; cat data/validation/final_100/results/report_confusion_matrix.csv; head -9 data/validation/final_100/misclassifications.md; ls -lh data/validation/final_100_replay.zip
````

## 432. Assistant reply

````text
The final validation is complete. On the **100 completely unseen reports**, the frozen classifier achieved **85.62% precision, 100% recall and 92.25% F1**.

Precision dropped from the development sample, primarily because of acknowledgements, review coordination and summaries that were still counted as feedback.

## 1. Validation methodology

| Parameter | Value |
|---|---:|
| Complete downloaded dataset | 4,202 |
| Previously used reports excluded | 300 |
| Eligible reports | 3,902 |
| Random seed | `20261228` |
| Sample size | 100 |
| Merged / Abandoned | 84 / 16 |
| Raw discussion records | 2,561 |
| Reference review comments | 250 |

I froze the classifier before drawing the sample and saved and checksummed the reference labels before running it.

**The reference labels are AI-assisted.** I assessed the raw discussions using the established rubric, including thread context, upload history and account metadata. There was no independent human verification.

## 2. Classification performance

| Metric | Original validation | After refinement | Final unseen sample |
|---|---:|---:|---:|
| Precision | 64.05% | 94.05% | **85.62%** |
| Recall | 100% | 100% | **100%** |
| F1 score | 78.09% | 96.93% | **92.25%** |
| False positives | 142 | 16 | 42 |
| False negatives | 0 | 0 | 0 |

The first two columns use the same earlier sample. The final column uses the new sample.

### Confusion matrix

| Actual (AI-assisted reference) | Predicted review | Predicted non-review |
|---|---:|---:|
| Review | 250 TP | 0 FN |
| Non-review | 42 FP | 2,269 TN |

The classifier flagged 28 uncertain records. All were negative in the reference and were excluded from the review count.

## 3. Individual report accuracy

This is particularly important for our hypotheses because we're using the number of review comments per report.

| Metric | Result |
|---|---:|
| Reports with exact counts | **79/100** |
| Reports within one comment | 94/100 |
| Overcounted reports | 21 |
| Undercounted reports | 0 |
| Mean absolute error | 0.42 |
| Median absolute error | 0 |
| Largest counting error | 8 |
| Total reference comments | 250 |
| Total predicted comments | 292 |

The classifier overcounted comments by **16.8% overall** in this sample.

There's an important distinction when separating reports with and without feedback.

| Reference group | Exact counts | Accuracy |
|---|---:|---:|
| Zero review comments | 57/63 | 90.48% |
| At least one review comment | 22/37 | 59.46% |

Six reports incorrectly appeared to have received feedback. Consequently, the estimated percentage of reports with zero review comments was 57%, compared with 63% in the reference.

### Largest discrepancies

| Report | Project | Reference | Classifier | Difference |
|---|---|---:|---:|---:|
| [984562](https://review.opendev.org/c/openstack/swift/+/984562) | Swift | 66 | 74 | +8 |
| [940798](https://review.opendev.org/c/openstack/openstacksdk/+/940798) | OpenStack SDK | 8 | 13 | +5 |
| [1010854](https://review.opendev.org/c/openstack/glance-specs/+/1010854) | Glance specs | 4 | 8 | +4 |
| [1012083](https://review.opendev.org/c/openstack/nova/+/1012083) | Nova | 18 | 22 | +4 |

## 4. Remaining misclassifications

| Category | False positives |
|---|---:|
| Acknowledgements | 15 |
| Review coordination | 13 |
| Summaries | 10 |
| CI rerun commands | 2 |
| Implementation-side replies | 2 |
| **Total** | **42** |

### Actual examples

| Report | Incorrectly included text | Reason |
|---|---|---|
| 1014222 | “Thanks for your patch!” | Acknowledgement |
| 1012875 | “readding vote” | Vote coordination |
| 1016323 | “recheck all fixes should be merged now” | CI rerun |
| 1012083 | “I see some unnecessary complexity in testing” | Summarizes accompanying inline findings |
| 940798 | “Fixed the trivial test failure” | Contributor reporting their own implementation change |

The last example is particularly interesting. The contributor uploaded patch sets 9–11 and posted that message just 12 seconds after uploading patch set 11. Their earlier genuine technical feedback was correctly retained.

The automation detection performed well. All 852 reference CI records and 55 declared review-agent records were excluded from the review count.

## 5. Sensitivity checks

| Evaluation scope | Precision | Recall | F1 |
|---|---:|---:|---:|
| Entire sample | 85.62% | 100% | 92.25% |
| Excluding two largest discussions | 83.33% | 100% | 90.91% |
| Excluding subjective boundary cases | 92.83% | 100% | 96.28% |

Before scoring, I marked 55 reference decisions as borderline. Of the 42 false positives, 25 came from those cases.

This shows that interpretation contributes considerably to the disagreement. The primary evaluation retains all of them.

## 6. Saved results and reproducibility

Everything is stored separately under `data/validation/final_100/`.

- [Detailed validation report](./data/validation/final_100/findings.md)
- [All 42 misclassifications with explanations](./data/validation/final_100/misclassifications.md)
- [Frozen reference labels](./data/validation/final_100/manual_reference.csv)
- [Sampled reports](./data/validation/final_100/sample.csv)
- [Performance metrics](./data/validation/final_100/results/metrics.csv)
- [Individual report comparisons](./data/validation/final_100/results/reports.csv)
- [Confusion matrix](./data/validation/final_100/results/confusion_matrix.csv)
- [Reproducible evaluation script](./final_validation.py)
- [Complete replay package — ZIP, 1.9 MB](./data/validation/final_100_replay.zip)

The ZIP includes the frozen code, selected raw JSON files, reference labels and results. I replayed it in a separate temporary directory and verified that all 12 scoring outputs were byte-for-byte identical.

The classifier, previous validation results and earlier analyses remain unchanged. **No full-dataset analysis has been run.**

## 7. My assessment

The classifier generalizes reasonably well at identifying individual review comments. However, the remaining overcounting deserves attention before interpreting H1, H2 and H3.

In particular, reports with more revisions and longer discussions may naturally accumulate more acknowledgements, summaries and coordination messages. That could inflate the observed relationship between patch-set count and review-comment count in H2.

I'd treat this final validation as the performance estimate for the current frozen classifier and explicitly document the potential measurement bias in our research report.
````

## 433. Prompt

````text
Okay lets leave the classifier as it is now. We've already refined it once and I don't want to keep adjusting the rules based on validation results

Since all 4202 reports are downloaded lets run the classification and dataset preparation scripts on the entire dataset

Check for missing values, duplicate records, inconsistent timestamps and any data quality issues. Also have a look at the uncertain classifications and see if there are any major recurring patterns

Give me a summary of the complete dataset including the total raw comments and messages, how many were included and excluded, the breakdown of exclusion categories and how many reports received zero review comments

Also show me the top 10 reports with the most review comments. Curious to see how different the full dataset is from our initial sample

Keep the previous sample results intact and don't run the visualizations or hypothesis tests yet
````

## 434. Assistant update

````text
I’ll verify that the classifier still matches the frozen version, then run both scripts into a separate full-dataset folder. I’ll audit the outputs, inspect recurring uncertain cases, and compare the results with the original 200 reports.
````

## 435. Command · completed · exit 0

````text
pwd; ls -lah; ls -lah data/analysis; ls -la data/validation; git status --short; cat prepare_dataset.py; tail -120 classify_comments.py; shasum -a 256 classify_comments.py data/validation/final_100/frozen/classify_comments.py; cat data/validation/final_100/freeze.json; head -2 data/analysis/first_200/{report_counts,analysis_dataset,classified_comments}.csv | cut -c1-900; df -h .
````

## 436. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib
dirs=[Path('data/analysis/first_50'),Path('data/analysis/first_200'),Path('data/validation')]
for i,files in enumerate([[p for d in dirs for p in d.rglob('*') if p.is_file()], list(Path('data').glob('*.json')), list(Path('.').glob('*.py')) if False else [Path('classify_comments.py'),Path('prepare_dataset.py'),Path('data/closed_changes_2026_11.csv')]]):
 h=hashlib.sha256()
 for p in sorted(files):
  h.update(str(p).encode())
  h.update(hashlib.sha256(p.read_bytes()).digest())
 print(i,len(files),h.hexdigest())
PY
````

## 437. Command · completed · exit 0

````text
.venv/bin/python classify_comments.py --output-dir data/analysis/all && .venv/bin/python prepare_dataset.py --csv data/analysis/all/report_counts.csv --json-dir data && ls -lh data/analysis/all
````

## 438. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
for g in (df,sf):
 print(len(g),g.project.nunique(),g.status.value_counts().to_dict())
 print(g[[k for k in g if k.endswith('_count') and k!='post_ci_review_comment_count']].sum().to_string())
 print(g.review_comment_count.describe(percentiles=[.25,.5,.75,.9,.95,.99]).to_dict())
 print('zero',sum(g.review_comment_count==0),'cond mean',g.review_comment_count[g.review_comment_count>0].mean())
 print('CI and notes',g.initial_ci_result.value_counts().to_dict(),g.data_quality_flags.value_counts().to_dict())
print('missing', {k:(g:=(df[k]=='').sum()).item() for k in df if (df[k]=='').any()})
print(df.sort_values(['review_comment_count','change_number'],ascending=[False,True])[['change_number','project','branch','status','subject','review_comment_count','unique_reviewer_count','uncertain_count','latest_patch_set_number']].head(12).to_string(index=False))
print(df[df.data_quality_flags!=''][['change_number','status','closed_utc','updated_utc','review_comment_count','data_quality_flags']].to_string(index=False))
print('Sample coverage',sf.closed_utc.min(),sf.closed_utc.max())
print('CI distinct',pd.crosstab(df.status,df.initial_ci_result))
print('status',df.groupby('status').review_comment_count.agg(['size','sum','max',lambda s:sum(s==0)]))
print('manifest updates',sum(df.closed_utc>df.updated_utc),sum(df.closed_utc<df.updated_utc),sum(df.updated_utc>='2026-12'))
print('diff zero',sum(df.total_lines_changed==0),'max diff', df.total_lines_changed.max(),'dups',df.duplicated().sum())
print('time',df.review_duration_hours.describe(),df.latest_patch_set_number.describe())
PY
````

## 439. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
unc=[];dec=Counter();cat=Counter();missing=Counter();nposts=0
for r in recs(a/"classified_comments.csv"):
 dec[r['decision'],r['source']]+=1
 cat[r["category"],r['source']]+=1
 if r["decision"]=="uncertain":unc.append(r)
 for f in ("author_id","owner_id","patch_set","timestamp_utc","thread_root_id","record_id","raw_text"):
  if not r[f]:missing[f]+=1
 nposts+=1
def rs(r):
 return re.sub('PS[0-9]+','PS#', re.sub(r'(post of )[^ ]+$',r'\1#',r['reason']))
def ex(r,limit=130):
 return (r['change_number'],r['source'],r['patch_set'],r['author_name'],' '.join(r['raw_text'].split())[:limit])
print(nposts,dec,cat,missing)
print(len(set(r['change_number'] for r in unc)),sum(df.uncertain_count>0),sum((df.uncertain_count>0)&(df.review_comment_count==0)))
print(Counter(rs(r) for r in unc))
for reason,count in Counter(rs(r) for r in unc).most_common():
 group=[r for r in unc if rs(r)==reason];print(reason,count,len(set(r['change_number'] for r in group)),Counter(r['source'] for r in group));print(ex(group[0]))
 if count>25:print(Counter(r['author_name'] for r in group).most_common(10))
print('top reports with uncertainty')
print(df.sort_values('uncertain_count',ascending=False)[['change_number','project','review_comment_count','uncertain_count']].head(10).to_string(index=False))
PY
````

## 440. Command · failed · exit 1

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
top=df.nlargest(10,"review_comment_count")
lookup=df.set_index('change_number').to_dict('index')
rr=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
for n in top.change_number:
 p=[r for r in rr if r['change_number']==str(n)]
 print(n,Counter(r["author_name"] for r in p),Counter(r['scope'] for r in p))
 print(" | ".join(" ".join(r['clean_text'].split())[:68] for r in (p[0],p[len(p)//2],p[-1])))
print("all after closure")
late=[r for r in rr if r['timestamp_utc']>lookup[int(r['change_number'])]['closed_utc']]
print(len(late),Counter(lookup[int(r['change_number'])]['status'] for r in late),sum(lookup[int(r['change_number'])]['review_comment_count']==n for r,n in Counter(i['change_number'] for i in late).items()))
for r in late[:16]:print(r['change_number'],r['timestamp_utc'][:19],' '.join(r['raw_text'].split())[:90])
print('unusual included')
print(Counter(r['author_name'] for r in rr if any(k in r['clean_text'].lower() for k in ["build failed","build succeeded","build successful","ci log:"," : failure in "," : success in ","test results for ","logs (all jobs)"])).most_common(40))
print("0 changed",df.loc[df.total_lines_changed==0,["change_number","status","project","subject"]].to_string(index=False))
print(df.nlargest(4,'review_duration_hours')[["change_number","status","project","created_utc","review_duration_hours"]].to_string(index=False))
PY
````

## 441. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
lookup=df.set_index('change_number').to_dict('index')
rr=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
late=[r for r in rr if r['timestamp_utc']>lookup[int(r['change_number'])]['closed_utc']]
print(len(late),Counter(lookup[int(r['change_number'])]['status'] for r in late),sum(lookup[int(k)]['review_comment_count']==n for k,n in Counter(i['change_number'] for i in late).items()))
for r in late[:16]:print(r['change_number'],r['timestamp_utc'][:19],' '.join(r['raw_text'].split())[:90])
print("unusual included",Counter(r['author_name'] for r in rr if any(k in r['clean_text'].lower() for k in ["build failed","build succeeded","build successful","ci log:"," : failure in "," : success in ","test results for ","logs (all jobs)"])).most_common(40))
print("0 changed",df.loc[df.total_lines_changed==0,["change_number","status","project","subject"]].to_string(index=False))
print(df.nlargest(4,'review_duration_hours')[["change_number","status","project","created_utc","review_duration_hours"]].to_string(index=False))
print("manifest closed range", df.closed_utc.min(),df.closed_utc.max())
print("max lines",df.nlargest(5,'total_lines_changed')[["change_number","total_lines_changed","project","subject"]].to_string(index=False))
PY
````

## 442. Command · completed · exit 0

````text
cat list_changes.py; cat fetch_change.py; cat requirements.txt
````

## 443. Assistant update

````text
Both scripts finished. The classifier counted 7,550 review comments, and 2,634 reports had none. The preparation script flagged 33 reports for reviews outside the creation-to-closure window. I’ll check those timestamps against the raw histories, along with the missing CI results and possible duplicates.
````

## 444. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
rr=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
for r in rr:
 if re.search(r'build (?:failed|succeeded|successful)|ci log:| : (?:failure|success) in |test results for |logs \(all jobs\)|(-|_)ci.* SUCCESS|^run[ _-].{0,15}ci$|^recheck\b',r['clean_text'],re.I): print(r['change_number'],r['source'],r['author_name'],r['author_id'], ' '.join(r["clean_text"].split())[:154])
print('AI disclosed',sum(r['ai_assistance_disclosed']=='True' for r in rr))
print("missing CI text")
for n in df.loc[df.initial_ci_missing_reason=='no_completed_ps1_build','change_number'][:12]:
 print(n,[m['message'][:120] for m in doc(n)['detail']['messages'] if m.get('tag')=='autogenerated:zuul:check' and m.get('_revision_number')==1][:2])
PY
````

## 445. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
from list_changes import closed_at
q=defaultdict(list); pc=Counter(); ev=Counter(); ci=Counter(); gaps=Counter(); flagged=defaultdict(list)
for rep in df.itertuples():
 n=rep.change_number
 raw=doc(n)
 info=raw['detail']; mes=info['messages']; cs=[c for items in raw['comments'].values() for c in items]
 ev.update(m.get('tag') for m in mes if 'gerrit:' in (m.get('tag') or ''))
 for k,v in [('closed', closed_at(info)!=rep.closed_utc),('updated', info['updated']!=rep.updated_utc),('subject',info['subject']!=rep.subject),('has old messages', 'messages' in raw),('mismatch old messages', 'messages' in raw and raw['messages']!=mes)]:
  if v:q[k].append(n)
 ps=info["current_revision_number"]
 mset={m['id'] for m in mes}; cset={c['id'] for c in cs}
 uploads={m.get('_revision_number') for m in mes if "Uploaded patch set" in m['message'][:24] or m.get('tag') in ['autogenerated:gerrit:newPatchSet','autogenerated:gerrit:newWipPatchSet'] or 'Published edit on patch set' in m['message'][:35]}
 allps={m.get('_revision_number') for m in mes if m.get('_revision_number') is not None}|{c.get('patch_set') for c in cs if c.get('patch_set') is not None}
 if ps!=max(allps or [-1]):q["highest_observed"].append((n,ps,max(allps or [-1])))
 if ps!=len(uploads):q["ps unequal uploads"].append((n,ps,len(uploads)))
 if ps!=len(allps):q['ps gaps'].append((n,ps,sorted(set(range(1,ps+1))-allps)))
 for c in cs:
  if not c.get("change_message_id"):q["no link"].append(n)
  elif c['change_message_id'] not in mset:q["unknown link"].append(n)
  if c.get('in_reply_to') and c['in_reply_to'] not in cset:q['dangling'].append(n)
 for key in ['change_id','id']:pc[key,info.get(key)]+=1
 if rep.initial_ci_result=="MISSING":
  if rep.initial_ci_missing_reason=='no_completed_ps1_build':
   for m in mes:
    if m.get('tag')=='autogenerated:zuul:check' and m.get('_revision_number')==1 and m.get('author',{}).get('_account_id')==22348:ci[re.sub(r'^Patch Set 1: [^\n]+\s*(\(\d+ comments?\)\s*)?','',m['message'])[:27]]+=1
  for m in mes:
   if " (check pipeline)" in m['message'] and m.get('_revision_number')==1 and m.get("author",{}).get("_account_id")==22348:q["possible wrong missing"].append((n,m.get("tag"),m['message'][:120]))
print(ev,ci)
for k,v in q.items():print(k,len(v),len(set(str(val) for val in v)),v[:8])
for k in ('change_id','id'):print(k,sum(c-1 for (t,v),c in pc.items() if t==k and c>1))

PY
````

## 446. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
det=Counter();egs={};rawps=[];other=[];rawMiss=Counter()
for r in df.itertuples():
 m=doc(r.change_number)['detail']['messages']
 for x in m:
  if x.get('_revision_number')!=1:continue
  auth=x.get("author") or {}
  if ' (check pipeline)' in x['message'] and x.get("tag")!='autogenerated:zuul:check':
   other.append((r.change_number,auth.get("name"),x.get("tag"),x['date'][:10],x['message'][:53].replace('\n',' '),r.initial_ci_result))
  if r.initial_ci_result=='MISSING' and auth.get('_account_id')==22348:
   body=re.sub(r'^Patch Set 1:[^\n]*\s*(\(\d+ comments?\)\s*)?','',x['message'])[:29].replace('\n',' ')
   tag=x.get('tag')
   det[tag,body]+=1
   egs[tag,body]=x['message'][:145].replace('\n',' ')
   if not tag and "Build" in body:rawps.append(r.change_number)
print(len(other),other[:15])
print("missing with untagged build",len(set(rawps)),Counter(rawps).most_common(10))
for (k,v),t in det.most_common(27):print(k,v,t)
for n in [719363,1013366,1014171,1014818]:
 m=doc(n)['detail']['messages']
 print(n,[(x.get('_revision_number'),x.get('tag'),x["message"][:75]) for x in m if "zuul" not in (x.get('tag') or '') and not x["message"].startswith("Patch Set")][:16])
PY
````

## 447. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
unc=[];dec=Counter();cat=Counter();missing=Counter();nposts=0
for r in recs(a/"classified_comments.csv"):
 dec[r['decision'],r['source']]+=1
 cat[r["category"],r['source']]+=1
 if r["decision"]=="uncertain":unc.append(r)
 for f in ("author_id","owner_id","patch_set","timestamp_utc","thread_root_id","record_id","raw_text"):
  if not r[f]:missing[f]+=1
 nposts+=1
def rs(r):
 return re.sub('PS[0-9]+','PS#', re.sub(r'(post of )[^ ]+$',r'\1#',r['reason']))
def ex(r,limit=130):
 return (r['change_number'],r['source'],r['patch_set'],r['author_name'],' '.join(r['raw_text'].split())[:limit])
auto=[r for r in unc if rs(r)=='Possible unmarked automation']
print(Counter(r['project'] for r in auto).most_common(10))
print("automation & blank tag",Counter((r['author_name'],r['source']) for r in auto if r['source']=='comment').most_common(12))
print("mismatch",Counter((r['author_name'], int(r['summary_count'])>int(r['linked_comment_count'])) for r in unc if rs(r).startswith("Announced")))
rep=[r for r in unc if rs(r).startswith('Possible repeated')]
print(Counter(r['change_number'] for r in rep))
print('rep', Counter(' '.join(r['clean_text'].split())[:32] for r in rep).most_common(10),Counter(r["author_id"]==r["owner_id"] for r in rep))
for r in unc:
 if rs(r).startswith("Reply has") or (rs(r).startswith("Announced") and r["author_name"]!="Zuul"):print(ex(r),r['linked_comment_count'],r['summary_count'])
print('project/node');print(Counter(r['project'] for r in unc).most_common(10))
for r in unc:
 if r['author_name']=="Raghavendra Tilay" and rs(r).startswith('Possible repeated'):print(ex(r));break
for r in unc:
 if r['source']=='comment' and rs(r)=='Possible unmarked automation':print(ex(r));break
PY
````

## 448. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
rr=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
t=Counter(' '.join(r['clean_text'].split())[:80] for r in rr)
print(t.most_common(30))
print([(s,num) for s,num in t.items() if re.fullmatch('(?:run|trigger|rerun)[- _].{1,40} CI',s,re.I)])
print(df[df.change_number.isin([797739,993565,1014704,1015936])][['change_number','project','status','review_comment_count','uncertain_count']])
for n in [797739,993565]:print(n,Counter(r['author_name'] for r in rr if r['change_number']==str(n)))
print("max top",df.review_comment_count.nlargest(10).sum())
print("percentages",*[round(100*m/n,3) for m,n in [(7550,82077),(73498,82077),(1029,82077),(2634,4202),(884,4202),(672,1029),(109,1029),(88,1029),(74,1029),(52,1029),(725,1029),(df.review_comment_count.nlargest(10).sum(),7550)]])
PY
````

## 449. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
rr=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
for filt in [lambda r:r["author_id"]=='14629',lambda r:r["author_id"]=='39082',lambda r:r["clean_text"].lower().startswith('generated new-release patch'),lambda r:re.fullmatch(r'(?i)(run|trigger|rerun)[- _].{1,40} CI',r["clean_text"])]:
 sub=[r for r in rr if filt(r)]
 print(len(sub),len(set(r['change_number'] for r in sub)),Counter(' '.join(r['clean_text'].split())[:110] for r in sub).most_common(10))
print(Counter((r['change_number'],r['author_name']) for r in rr if re.fullmatch(r'(?i)(run|trigger|rerun)[- _].{1,40} CI',r["clean_text"])))
for r in rr:
 if r['author_id']=='14629' and not r["clean_text"].startswith("Build failed"): print(r['clean_text'][:240])
for n in [632319,575412,548966,624876,657089,658785,574679]:
 print(n,doc(n)['detail']['project'],doc(n)['detail']['status'])

PY
````

## 450. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
print('sample counted identical:',(df.iloc[:200].review_comment_count==sf.review_comment_count).all())
n=df.loc[df.review_comment_count==0,'change_number'];print('more than 14',sum(df.review_comment_count>14))
print([doc(i)["detail"].keys() for i in (797739,1014464)][:1])
print(df[df.change_number.isin([797739,993565,1014704,1015936])][['change_number','project','status','review_comment_count','uncertain_count']].to_string(index=False))
print('raw', df.raw_message_count.min())
print(df.groupby('status').agg(n=('change_number','count'),post_count=('review_comment_count','sum')))
print('spec reviews', df.loc[df.project.str.endswith('-specs'),'review_comment_count'].sum())
print('prev unique', sf.review_comment_count.max(),sf.nlargest(1,'review_comment_count')[['change_number','project']])
PY
````

## 451. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
qc=Counter();eg={};ids=Counter();stats=Counter()
for r in df.itertuples():
 n=r.change_number
 o=doc(n)['detail'];c=o.get('total_comment_count',0)-r.raw_comment_count
 ids[o['change_id']]+=1
 qc[c]+=1
 eg[c]=(n,o.get('total_comment_count'),r.raw_comment_count,o.get('unresolved_comment_count'))
 if c: stats[r.status]+=1
print(qc,list(eg.items())[:15],stats)
print('reused change_id:',sum(1 for k,v in ids.items() if v>1),sum(v for k,v in ids.items() if v>1))
PY
````

## 452. Assistant update

````text
The 33 flagged reports contain 47 counted posts after closure. I’ll keep them under the full-history rule. I also found seven older reports with patch-set-1 Zuul results that lack the tag the preparation script requires. I’ll list those separately and leave their CI values as `MISSING`.
````

## 453. File edit · completed

````text
add $PROJECT/audit_dataset.py
````

## 454. Command · completed · exit 0

````text
.venv/bin/python audit_dataset.py && cat data/analysis/all/audit/{decisions,categories,uncertain_patterns,legacy_ci_messages}.csv
````

## 455. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
reviewed=[r for r in recs(a/'classified_comments.csv') if r['decision']=='included']
cases=[r for r in reviewed if re.fullmatch(r"generated new-release patch(?: on stable branch)?, looks OK(?:[,.] fast-approving)?\.?",r['clean_text'],re.I)]
print("approval",len(cases),Counter(r["project"] for r in cases),Counter(r["clean_text"] for r in cases).most_common())
counts=Counter(r['change_number'] for r in cases);print('sole',sum(counts[str(row.change_number)]==row.review_comment_count and row.review_comment_count>0 for row in df.itertuples()))
print('CI total',df.loc[df.initial_ci_result!='MISSING','post_ci_review_comment_count'].astype(int).sum())
print('CI reason',pd.crosstab(df.initial_ci_missing_reason,df.status))
print("CI contribution legacy",df.loc[df.change_number.isin([632319,575412,548966,624876,657089,658785,574679]),['change_number','initial_ci_missing_reason']].to_string(index=False))
print('aggregate',sum(df.review_comment_count==1),sum(df.review_comment_count>=10),len(set(r['author_id'] for r in reviewed)),Counter(r["source"] for r in reviewed))
print('zero lines',Counter(df.loc[df.total_lines_changed==0,'status']))
print('mean',df.review_comment_count.mean(),sf.review_comment_count.mean(),df.review_comment_count.mean()/sf.review_comment_count.mean(),sum(df.review_comment_count>14))
print('simple stats',df.loc[df.review_comment_count>0,'review_comment_count'].describe().to_dict(),sf.loc[sf.review_comment_count>0,'review_comment_count'].describe().to_dict())
print('zero rate',2634/4202, .74-2634/4202)
print("CI rule details")
for n in [797739,993565,1014704]:
 print(n,df[df.change_number==n].url.item())
print('decisions')
print(Counter((r['source'],r['decision']) for r in recs(first/'classified_comments.csv')))
print("top 10")
for i,r in df.nlargest(10,'review_comment_count').iterrows(): print(r.url,r.review_comment_count, r.subject)
print("hint counts")
candidates=[r for r in reviewed if re.fullmatch(r"(?i)(run|trigger|rerun)[- _].{1,40} CI",r['clean_text']) or r["author_id"] in ('14629','39082')]+cases
print(len(candidates),len(set(r['change_number'] for r in candidates)))
PY
````

## 456. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
print(df.groupby('status').agg({'review_comment_count':'sum','raw_message_count':'sum','raw_comment_count':'sum','uncertain_count':'sum'}).to_string())
print(df.groupby('initial_ci_result').agg({'review_comment_count':'sum'}).to_string())
print(len(df[df.review_duration_hours>24*365]),sum(df.created_utc<'2026-11-01'),sum(df.review_duration_hours<1))
print('categories',sum([30941,17490,9776,6563,5434,2254,980,59,1]))
print(df.loc[df.review_comment_count>0,'review_comment_count'].sum(),df.review_comment_count.sum())
print(sum(df.review_comment_count>sf.review_comment_count.max()))
print("relative",round(7550/82077*100,3),round(73498/82077*100,3),round(1029/82077*100,3),round(7377/7550*100,3))
print("sample latest",sf.iloc[-1].change_number)
print('post-out') 
late=pd.read_csv(a/'audit'/'post_closure_reviews.csv')
print(late.groupby('status').change_number.nunique())
print("unc by type",Counter(r['reason_group'] for r in recs(a/'audit'/'uncertain.csv') if r['change_number'] in set(df[df.review_comment_count==0].change_number.astype(str))))

PY
````

## 457. File edit · completed

````text
update $PROJECT/audit_dataset.py
````

## 458. Command · completed · exit 0

````text
.venv/bin/python audit_dataset.py && cat data/analysis/all/audit/sample_comparison.csv && git status --short
````

## 459. Assistant update

````text
All 82,077 raw records matched the classified export, and every report’s counts reconciled. Possible automation accounts for 672 of the 1,029 uncertain posts. I also found recurring approvals and CI notices among the included posts, so I’ll save those examples separately for inspection without changing any decisions.
````

## 460. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
from audit_dataset import write, POST_FIELDS
included=[r for r in recs(a/'classified_comments.csv') if r["decision"]=="included"]
notes=[]
for r in included:
 msg=r['clean_text']
 if re.fullmatch(r"generated new-release patch(?: on stable branch)?, looks OK(?:[,.] fast-approving)?\.?",msg,re.I):
  why="Routine approval of generated release change"
 elif re.fullmatch(r"(?i)(run|trigger|rerun)[- _].{1,40} CI",msg):
  why="Standalone vendor CI request"
 elif (r["author_name"]=="HPE Proliant" and msg.startswith(("Build failed.","This change depends on","Merge Failed."))) or ('HPE AlletraMP Jenkins' in msg and '(This includes wait time)' in msg and 'CI log:' in msg):
  why="Apparent CI build or dependency outcome"
 else:continue
 notes.append(dict(**r,audit_note=why,url=df.loc[df.change_number==int(r['change_number']),'url'].item()))
print(Counter(r['audit_note'] for r in notes),len(set(r['change_number'] for r in notes)))
write("included_spot_checks.csv",notes,("audit_note","url",*POST_FIELDS))
reasons=Counter(r['reason_group'] for r in recs(a/'audit'/'uncertain.csv'))
print(sum(reasons.values()),sum(n for reason,n in reasons.most_common()[6:]))
print('vendor repeated',sum(r["reason_group"].startswith("Possible repeated") and bool(re.fullmatch(r'(?i)run[- _].{1,60} CI', r['clean_text'] if 'clean_text' in r else r['raw_text'].strip())) for r in recs(a/'audit'/'uncertain.csv')))
print(Counter(r['change_number'] for r in notes if r['audit_note'].startswith("Apparent")))
print(sum(df.review_comment_count==0),df.initial_ci_missing_reason.value_counts().to_dict())
print(sum(df.review_comment_count>0))
print([(r['change_number'],r['initial_ci_timestamp_utc'],r['data_quality_flags']) for r in recs(a/'audit'/'top_10.csv')])
PY
````

## 461. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
print('by count CI review reason exact date')
for r in recs(a/'audit'/'uncertain.csv'):
 if r['reason_group']=='Possible unmarked automation' and r['author_name']=='Pure Storage Third-Party CI':
  print(r['change_number'],r['raw_text'][:70]);break
print('after-close older counts exact',sum(df.uncertain_count>0), (df.loc[df.review_comment_count==0,'uncertain_count']>0).sum())
print('counts',[(k,round(k/1029*100,1)) for k in [672,109,93,74,34,29,18]])
print(df.nlargest(10,"review_comment_count")[["review_comment_count","inline_comment_count","general_comment_count","latest_patch_set_number"]].to_string(index=False))
print('legacy copy status',doc(996822).keys())
print('Sole approvals',df[df.change_number.isin([int(r['change_number']) for r in recs(a/'audit'/'included_spot_checks.csv') if r['audit_note'].startswith('Routine')])].review_comment_count.value_counts().to_dict())
PY
````

## 462. File edit · completed

````text
add $PROJECT/data/analysis/all/summary.md
````

## 463. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import hashlib
dirs=[Path('data/analysis/first_50'),Path('data/analysis/first_200'),Path('data/validation')]
for i,files in enumerate([[p for d in dirs for p in d.rglob('*') if p.is_file()], list(Path('data').glob('*.json')), list(Path('.').glob('*.py')) if False else [Path('classify_comments.py'),Path('prepare_dataset.py'),Path('data/closed_changes_2026_11.csv')]]):
 h=hashlib.sha256()
 for p in sorted(files):
  h.update(str(p).encode())
  h.update(hashlib.sha256(p.read_bytes()).digest())
 print(i,len(files),h.hexdigest())
PY
````

## 464. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd
from pathlib import Path
import csv,json,collections,re
from collections import Counter,defaultdict
csv.field_size_limit(32*1024*1024)
d=Path("data")
a=d/'analysis'/'all'
first=d/'analysis'/'first_200'
df=pd.read_csv(a/'analysis_dataset.csv',keep_default_na=False)
sf=pd.read_csv(first/'analysis_dataset.csv',keep_default_na=False)
def recs(p):
 with p.open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def doc(n):return json.loads((d/f'{n}.json').read_text())
import hashlib,zipfile
print('source counts')
print(df.groupby('status').agg({'change_number':'size','raw_message_count':'sum','raw_comment_count':'sum'}))
print('blank values',[(r['field'],r['blank_rows']) for r in recs(a/'audit'/'missing_values.csv') if int(r['blank_rows'])])
assert not [s for s in re.findall(r'\]\(([^)]+)\)',(a/'summary.md').read_text()) if '://' not in s and not (a/s).exists()]
assert all(int(r['messages'])+int(r['comments'])==int(r['total']) for r in recs(a/'audit/categories.csv'))
assert sum(int(r['total']) for r in recs(a/'audit/categories.csv') if r["category"] not in ['uncertain','review'])==73498
assert sum(1 for r in recs(a/'audit/uncertain.csv'))==1029
assert sum(1 for r in recs(a/'audit/included_spot_checks.csv'))==70
assert sum(1 for r in recs(a/'audit/post_closure_reviews.csv'))==47
assert (a/'report_counts.csv').exists()
files=sorted(p for p in a.rglob('*') if p.is_file() and p.suffix in ['.md','.csv'])
checksums={str(p.relative_to(a)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
print('output files',len(files))
(a/'checksums.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in checksums.items()))
zfile=a.parent/'all_4202.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in files+[a/'checksums.sha256']: z.write(p, str(p.relative_to(a)))
with zipfile.ZipFile(zfile) as z:
 assert z.testzip() is None
 assert all(hashlib.sha256(z.read(fname)).hexdigest()==digest for fname,digest in checksums.items())
print(zfile,zfile.stat().st_size)
PY
````

## 465. Assistant reply

````text
The full dataset is ready. All **4,202 reports** were classified and prepared using the frozen classifier.

The biggest difference from our initial sample is that **62.68% of reports received zero review comments**, compared with 74% previously. The average number of comments has also more than doubled.

## 1. Complete dataset summary

| Metric | First 200 | Full dataset |
|---|---:|---:|
| Reports | 200 | 4,202 |
| Merged | 172 | 3,554 |
| Abandoned | 28 | 648 |
| Unique projects | 83 | 435 |
| Raw messages | 2,257 | 64,638 |
| Raw comments | 345 | 17,439 |
| Total raw records | 2,602 | 82,077 |
| Included review comments | 137 | **7,550** |
| Excluded records | 2,464 | 73,498 |
| Uncertain records | 1 | 1,029 |
| Reports with zero reviews | 148 | 2,634 |
| Percentage with zero reviews | 74.00% | **62.68%** |
| Mean reviews per report | 0.685 | 1.797 |
| Median | 0 | 0 |
| Maximum | 14 | 241 |
| Mean among reports with feedback | 2.63 | 4.82 |

The original sample covered only November 1 through early November 3. The complete dataset contains **106 reports exceeding the original maximum of 14 comments**.

The distribution is considerably more skewed than our initial sample suggested.

## 2. Classification breakdown

### By data source

| Source | Raw | Included | Excluded | Uncertain |
|---|---:|---:|---:|---:|
| Messages | 64,638 | 173 | 63,728 | 737 |
| Comments | 17,439 | 7,377 | 9,770 | 292 |
| **Total** | **82,077** | **7,550** | **73,498** | **1,029** |

Among the 7,550 included reviews:

- **5,217** were inline comments.
- **2,333** were general discussion posts.
- **1,132** were reviewer replies, overlapping the two categories above.

The 173 included messages confirm that collecting both Gerrit endpoints was worthwhile.

### Exclusion categories

| Category | Records |
|---|---:|
| Bots and automated build notifications | 30,941 |
| Gerrit system events | 17,490 |
| Comment counts and summaries | 9,776 |
| Vote-only messages | 6,563 |
| Change owner comments | 5,434 |
| CI commands and operational coordination | 2,254 |
| Acknowledgements | 980 |
| Non-owner implementation updates | 59 |
| Metadata | 1 |
| Duplicate or empty records | 0 |
| **Total excluded** | **73,498** |

The 1,029 uncertain records are kept separately and do not contribute to `review_comment_count`.

## 3. Top 10 reports by review comments

All ten were merged.

| Rank | Change | Project | Subject | Reviews |
|---:|---|---|---|---:|
| 1 | [1008081](https://review.opendev.org/c/openstack/nova-specs/+/1008081) | nova-specs | Cross-cell live migration | **241** |
| 2 | [975635](https://review.opendev.org/c/openstack/nova-specs/+/975635) | nova-specs | Atomic PCI passthrough groups | **173** |
| 3 | [971174](https://review.opendev.org/c/openstack/cinder/+/971174) | cinder | NetApp snapshot and cache acceleration | **115** |
| 4 | [981400](https://review.opendev.org/c/openstack/swift/+/981400) | swift | Prometheus metrics for dispersion reports | **77** |
| 5 | [984562](https://review.opendev.org/c/openstack/swift/+/984562) | swift | Quarantine on hash-location mismatch | **74** |
| 6 | [1016341](https://review.opendev.org/c/starlingx/docs/+/1016341) | starlingx/docs | Intel hybrid timing sources | **66** |
| 7 | [1014016](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016) | openstack-armada-app | Masakari failover segment creation | **65** |
| 8 | [1007018](https://review.opendev.org/c/starlingx/utilities/+/1007018) | starlingx/utilities | Prevent local collection hangs | **64** |
| 9 | [1006205](https://review.opendev.org/c/openstack/ironic-specs/+/1006205) | ironic-specs | BMC management workflows | **57** |
| 10 | [970214](https://review.opendev.org/c/openstack/glance-specs/+/970214) | glance-specs | Temporary URLs for stored images | **52** |

These ten reports account for **984 comments, or 13.03% of all review feedback**.

Interestingly, four of the top ten are specification changes. That's worth remembering when interpreting our later analyses of code change size.

## 4. Data quality checks

### Integrity and completeness

| Check | Result |
|---|---|
| Missing JSON files | 0 |
| Duplicate change numbers | 0 |
| Duplicate raw record keys | 0 |
| Missing insertion/deletion values | 0 |
| Missing patch set numbers | 0 |
| Missing review counts | 0 |
| Reports closed before creation | 0 |
| Incorrect November closure dates | 0 |
| Report counts disagreeing with classified records | 0 |
| Reports with zero lines changed | 8 |
| Reports with quality flags | 33 |

All 82,077 classified records matched their original JSON records.

There were also 174 reused Gerrit `Change-Id` strings across 537 reports. The numeric change numbers remain unique, so our existing approach to identifying reports is appropriate.

### Missing initial CI results

| Initial CI result | Reports | Percentage |
|---|---:|---:|
| Passed | 2,478 | 58.97% |
| Failed | 840 | 19.99% |
| Missing | 884 | 21.04% |

The 884 missing results break down as follows.

| Reason | Reports |
|---|---:|
| Checks available only on later patch sets | 467 |
| No matching tagged Zuul check | 382 |
| Patch set 1 check without a completed build | 35 |

I found seven older reports containing Zuul results from 2018–2019 that lack the expected automation tag. They remain classified as missing under our existing extraction rules.

Missing CI timestamps and post-CI review counts remain blank.

### Timestamp inconsistencies

I found **47 included comments across 33 reports posted after closure**.

Some are genuine follow-up discussions. For example, [970214](https://review.opendev.org/c/openstack/glance-specs/+/970214) received additional feedback about HTTP response codes after merging.

Ten reports received their only counted feedback after closure.

I've retained these comments because we agreed to collect the entire discussion history. The affected reports are flagged in the dataset. This matters because review duration ends at closure while our discussion counts extend beyond it.

## 5. Uncertain classifications

The 1,029 uncertain records represent 1.25% of all raw records and occur across 219 reports.

| Recurring pattern | Records | Percentage |
|---|---:|---:|
| Possible unmarked automation | 672 | 65.3% |
| Announced and linked comment counts differ | 109 | 10.6% |
| Possible repeated or cross-posted text | 93 | 9.0% |
| Ambiguous contributor role | 74 | 7.2% |
| Short responses needing context | 34 | 3.3% |
| Possible summaries | 29 | 2.8% |
| Other | 18 | 1.7% |

A few notable findings:

- **Cinder and Manila** account for 725 uncertain records.
- Pure Storage Third-Party CI and Dell Openstack CI account for 356 possible automation cases.
- Zuul accounts for 107 of the 109 comment-count discrepancies.
- 71 potential repeated posts resemble vendor CI commands.

### Remaining classification limitations

I also spot-checked included records and identified 70 candidates for possible false positives.

| Pattern | Candidates |
|---|---:|
| Routine generated-release approvals | 43 |
| Standalone vendor CI commands | 14 |
| Apparent automated CI results | 13 |

For example, “generated new-release patch, looks OK, fast-approving.” was repeatedly counted as feedback. In 37 reports, a routine release approval was the only counted review.

These are targeted observations, not an exhaustive error estimate. I've preserved the classifications exactly as generated.

## 6. Saved files

Everything is under `data/analysis/all/`.

| File | Contents |
|---|---|
| [Analysis dataset](./data/analysis/all/analysis_dataset.csv) | All 4,202 reports with analysis variables |
| [Report counts](./data/analysis/all/report_counts.csv) | Aggregated classification counts |
| [Classified comments](./data/analysis/all/classified_comments.csv) | All 82,077 records and classification reasons |
| [Complete summary](./data/analysis/all/summary.md) | Findings and data quality notes |
| [Top 10 reports](./data/analysis/all/audit/top_10.csv) | Ranked reports with all variables |
| [Uncertain classifications](./data/analysis/all/audit/uncertain.csv) | All 1,029 uncertain records |
| [Post-closure reviews](./data/analysis/all/audit/post_closure_reviews.csv) | Timestamp exceptions |
| [Included spot checks](./data/analysis/all/audit/included_spot_checks.csv) | Potential residual classification errors |
| [Quality audit script](./audit_dataset.py) | Reproducible integrity checks |

**[Download the complete dataset and audit results as a ZIP](./data/analysis/all_4202.zip)** — 14.3 MB.

I verified that the raw JSON files, frozen classifier, preparation script, previous samples and validation results are unchanged.

No visualizations or hypothesis tests have been run.
````

## 466. Prompt

````text
Lets move on to the final visualizations using all 4202 reports

Since we're dealing with a maximum of 241 comments now, update the existing visualization script so the distribution is actually readable. Keep the histogram and box plot but also add a grouped bar chart with ranges like 0, 1, 2, 3-4, 5-9, 10-19, 20-49, 50-99 and 100+

I'm also curious about how concentrated the comments are. Calculate what percentage of all comments come from the top 1%, 5% and 10% of reports and visualize that using a cumulative distribution curve

Include the descriptive statistics and the 90th, 95th and 99th percentiles as well

Keep the figures clean and suitable for the final report. Don't remove any outliers and leave the previous sample results untouched

We'll rerun the hypotheses afterwards
````

## 467. Assistant update

````text
I’ll inspect the existing visualization script, then update it for the full dataset. I’ll keep every outlier visible, save the new figures separately, and verify the concentration percentages against the report counts.
````

## 468. Command · completed · exit 0

````text
pwd; git status --short; ls -l; cat visualize_comments.py; ls -lh data/analysis/{first_200,all}; cat requirements.txt; head -2 data/analysis/all/report_counts.csv; cat data/analysis/all/audit/sample_comparison.csv
````

## 469. Command · completed · exit 0

````text
find data/analysis/first_200 data/analysis/first_50 data/validation -type f -exec shasum -a 256 {} + | sort; shasum -a 256 data/analysis/all/*.csv classify_comments.py prepare_dataset.py analyze_h*.py
````

## 470. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import math,pandas as pd
a=pd.read_csv('data/analysis/all/report_counts.csv').review_comment_count.sort_values(ascending=False)
print(a.value_counts().sort_index().to_dict())
for s in [a,a[a>0]]:
 print(s.describe(percentiles=[.25,.5,.75,.9,.95,.99]))
 print('max %',s.max()/s.sum()*100,'pct>=20',(s>=20).mean()*100)
for p in (1,5,10):
 n=p*len(a)/100
 for k in (round(n),math.ceil(n)):
  c=a.head(k).sum(); print(n,k,c,c/a.sum()*100,k/len(a)*100,a.iloc[k-1],a.iloc[k])
print('grouped')
for left,right in zip([0,1,2,3,5,10,20,50,100],[1,2,3,5,10,20,50,100,999]):
 sub=a[(a>=left)&(a<right)];print(left,len(sub),100*len(sub)/len(a),sub.sum(),100*sub.sum()/a.sum())
print('50% reached at',(a.cumsum()<a.sum()/2).sum()+1,'90% at',(a.cumsum()<a.sum()*.9).sum()+1)
PY
ls -lh data/analysis/first_200/figures; cat data/analysis/first_200/figures/descriptive_statistics.csv; ls /usr/bin/sips
````

## 471. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import numpy as np,pandas as pd
a=pd.read_csv('data/analysis/all/report_counts.csv').review_comment_count
for lo,step in [(10,10),(20,10),(20,5),(0,10)]:
 print(lo,[(i,((a>=i)&(a<i+step)).sum().item()) for i in range(lo,242,step)])
print('other percentiles',a[a>=20].count())
for s in [a,a[a>0]]:
 q1,q3=s.quantile([.25,.75])
 print(len(s),q1,q3, q3+1.5*(q3-q1), (s > q3+1.5*(q3-q1)).sum())
PY
````

## 472. Assistant update

````text
The busiest report has 241 comments, while 95% of reports have eight or fewer. I’ll split the histograms into clearly labeled ranges and use a log scale that includes zero for the box plot. For the concentration curve, I’ll rank reports by comment count and round each cutoff to the nearest whole report.
````

## 473. File edit · completed

````text
update $PROJECT/visualize_comments.py
````

## 474. Command · completed · exit 0

````text
cat visualize_comments.py
````

## 475. File edit · completed

````text
update $PROJECT/visualize_comments.py
````

## 476. File edit · completed

````text
update $PROJECT/visualize_comments.py
````

## 477. Command · completed · exit 0

````text
.venv/bin/python visualize_comments.py && ls -lh data/analysis/all/figures/ && cat data/analysis/all/figures/comment_ranges.csv
````

## 478. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from visualize_comments import *
from tempfile import mkdtemp
dest = Path(mkdtemp())
print(dest)
data=read_reports(DEFAULT_CSV)
lab=dataset_label(DEFAULT_CSV,len(data))
period="   /   01 NOV 2026 – 30 NOV 2026 UTC"
c=data[METRIC];p=c[c>0]
sns.set_theme(style="white", font="DejaVu Sans", rc={"axes.labelcolor": INK})
for name,fig in [
 ("review_histogram",histogram(c,lab,period)),
 ("feedback_histogram",histogram(p,lab,period,positive=True)),
 ("review_boxplot",box_plot(c,p,lab,period)),
 ("comment_ranges",grouped_bars(by_range(c),lab,period)),
 ("comment_concentration",concentration_plot(*concentration(c),lab,period))]:
 fig.savefig(dest/(name+'.png'),dpi=90)
 plt.close(fig)
PY
````

## 479. Image inspected

````text
file://$TMPDIR/tmp8u5n_gwo/review_histogram.png
````

## 480. Image inspected

````text
file://$TMPDIR/tmp8u5n_gwo/feedback_histogram.png
````

## 481. Image inspected

````text
file://$TMPDIR/tmp8u5n_gwo/review_boxplot.png
````

## 482. Image inspected

````text
file://$TMPDIR/tmp8u5n_gwo/comment_ranges.png
````

## 483. Image inspected

````text
file://$TMPDIR/tmp8u5n_gwo/comment_concentration.png
````

## 484. Assistant update

````text
The top 10% of reports received 73.79% of all review comments. The grouped chart also shows the share of reports in each range alongside the share of comments they received. I’ll check the bin totals, percentile calculations and plotted outliers against the source CSV before packaging the figures.
````

## 485. Command · completed · exit 0

````text
git diff --stat; cat data/analysis/all/figures/descriptive_statistics.csv; git status --short; .venv/bin/python - <<'PY'
from visualize_comments import *
a=read_reports(DEFAULT_CSV)[METRIC].sort_values(ascending=False)
print(a.head(148).sum(),a.head(149).sum())
print((a.head(149).sum())/a.sum()*100)
print('thresholds',[(int(k),sum(a>k),sum(a==k)) for k in [24,8,4]])
print('high',a[a>=10].size,a[a>=10].sum())
PY
````

## 486. File edit · completed

````text
update $PROJECT/visualize_comments.py
````

## 487. File edit · completed

````text
add $PROJECT/test_visualize_comments.py
````

## 488. Command · completed · exit 0

````text
.venv/bin/python -m unittest -v test_visualize_comments
````

## 489. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from visualize_comments import *
from tempfile import mkdtemp
dest = Path(mkdtemp())
print(dest)
data=read_reports(DEFAULT_CSV)
lab=dataset_label(DEFAULT_CSV,len(data))
period="   /   01 NOV 2026 – 30 NOV 2026 UTC"
c=data[METRIC];p=c[c>0]
sns.set_theme(style="white", font="DejaVu Sans", rc={"axes.labelcolor": INK})
for name,fig in [
 ("review_histogram",histogram(c,lab,period)),
 ("feedback_histogram",histogram(p,lab,period,positive=True)),
 ("review_boxplot",box_plot(c,p,lab,period)),
 ("comment_ranges",grouped_bars(by_range(c),lab,period)),
 ("comment_concentration",concentration_plot(*concentration(c),lab,period))]:
 fig.savefig(dest/(name+'.png'),dpi=90)
 plt.close(fig)
PY
````

## 490. Image inspected

````text
file://$TMPDIR/tmppokjgedp/feedback_histogram.png
````

## 491. Image inspected

````text
file://$TMPDIR/tmppokjgedp/comment_concentration.png
````

## 492. Command · completed · exit 0

````text
.venv/bin/python visualize_comments.py && git diff --check; git status --short
````

## 493. File edit · completed

````text
add $PROJECT/data/analysis/all/figures/README.md
````

## 494. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import csv,math,statistics,zipfile,xml.etree.ElementTree as ET
from PIL import Image
a=Path('data/analysis/all')
f=a/'figures'
def read(path):
 with path.open(encoding='utf-8',newline='') as stream:
  return list(csv.DictReader(stream))
v=sorted((int(r['review_comment_count']) for r in read(a/'report_counts.csv')),reverse=True)
n=len(v)
t=sum(v)
assert n==4202 and t==7550 and v[0]==241 and v.count(0)==2634
assert sum(v[:148])<t/2<=sum(v[:149])==3781
for arow,values in zip(read(f/'descriptive_statistics.csv'),[v,[x for x in v if x>0]]):
 assert int(arow['reports'])==len(values) and int(arow['total_review_comments'])==sum(values)
 assert math.isclose(float(arow['mean']),statistics.mean(values))
 assert math.isclose(float(arow['sample_std_dev']),statistics.stdev(values))
 q=statistics.quantiles(values,n=100,method='inclusive')
 for field,quant in [('q1',25),('median',50),('q3',75),('p90',90),('p95',95),('p99',99)]:assert math.isclose(float(arow[field]),q[quant-1])
rangs=read(f/'comment_ranges.csv')
for r,(lo,hi) in zip(rangs,[(0,0),(1,1),(2,2),(3,4),(5,9),(10,19),(20,49),(50,99),(100,241)],strict=True):
 group=[v1 for v1 in v if lo<=v1<=hi]
 assert (int(r['reports']),int(r['review_comments']))==(len(group),sum(group))
curve=read(f/'cumulative_shares.csv')
assert len(curve)==n+1
s=0
for k,r in enumerate(curve):
 if k:s+=v[k-1]
 assert int(r['reports'])==k and int(r['review_comments'])==s
 assert math.isclose(float(r['comment_percent']),100*s/t)
 assert math.isclose(float(r['report_percent']),100*k/n)
for p,r in zip([1,5,10],read(f/'concentration.csv'),strict=True):
 k=round(n*p/100)
 assert int(r['reports'])==k and math.isclose(float(r['comment_percent']),100*sum(v[:k])/t)
 assert int(r['review_comments'])==sum(v[:k])
print('Verified all ranks, range boundaries and descriptive statistics.')
assert len(list(f.glob('*.png')))==len(list(f.glob('*.svg')))==5
for p in sorted(f.glob("*.png")):
 with Image.open(p) as img:
  assert min(img.size)>=2100 and round(img.info['dpi'][0])==300
  print(p.name,img.size)
  img.verify()
 assert ET.parse(p.with_suffix('.svg')).getroot().tag.endswith('svg')
pack=a/'review_figures.zip'
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(f.iterdir()):
  if p.is_file() and p.suffix in ['.png','.svg','.md','.csv']:z.write(p,p.name)
with zipfile.ZipFile(pack) as z:
 assert z.testzip() is None and len(z.namelist())==15
 print(pack,pack.stat().st_size,'bytes')

PY
````

## 495. Command · completed · exit 0

````text
find data/analysis/first_200 data/analysis/first_50 data/validation -type f -exec shasum -a 256 {} + | sort; shasum -a 256 data/analysis/all/*.csv classify_comments.py prepare_dataset.py analyze_h*.py
````

## 496. Assistant reply

````text
Generated all five final figures using the complete **4,202-report dataset**, retaining every outlier, including the maximum of 241 comments.

The most interesting finding is how concentrated the discussion is. **Just 149 reports (3.55%) received more than half of all review comments.**

[Download all figures, statistics and report captions — ZIP](./data/analysis/all/review_figures.zip)

## 1. Distribution of review comments

[View full histogram](./data/analysis/all/figures/review_histogram.png) · [View feedback-only histogram](./data/analysis/all/figures/feedback_histogram.png) · [View box plot](./data/analysis/all/figures/review_boxplot.png)

I divided the histograms into three panels with independent frequency scales so the long tail remains readable. The box plot uses a logarithmic `count + 1` scale, preserving zero values and displaying every outlier.

### Grouped distribution

[View grouped bar chart](./data/analysis/all/figures/comment_ranges.png)

The chart compares each group's percentage of reports against its percentage of total review comments.

| Comments per report | Reports | % of reports | % of comments |
|---|---:|---:|---:|
| 0 | 2,634 | 62.68% | 0.00% |
| 1 | 624 | 14.85% | 8.26% |
| 2 | 291 | 6.93% | 7.71% |
| 3–4 | 258 | 6.14% | 11.56% |
| 5–9 | 219 | 5.21% | 18.58% |
| 10–19 | 111 | 2.64% | 20.26% |
| 20–49 | 54 | 1.29% | 19.91% |
| 50–99 | 8 | 0.19% | 6.70% |
| 100+ | 3 | 0.07% | 7.01% |
| **Total** | **4,202** | **100%** | **100%** |

Only 176 reports received ten or more comments, yet they account for **53.88% of all feedback**.

## 2. Concentration of review comments

[View cumulative concentration curve](./data/analysis/all/figures/comment_concentration.png)

| Highest-ranked reports | Number of reports | Comments | Share of all comments |
|---|---:|---:|---:|
| Top 1% | 42 | 2,034 | **26.94%** |
| Top 5% | 210 | 4,356 | **57.70%** |
| Top 10% | 420 | 5,571 | **73.79%** |

The curve ranks reports from most to fewest comments, including zero-comment reports. Each cutoff is rounded to the nearest whole report.

The distribution is highly concentrated. Almost three-quarters of all review comments occurred on just one-tenth of the reports.

## 3. Descriptive statistics

| Statistic | All reports | Reports with feedback |
|---|---:|---:|
| Number of reports | 4,202 | 1,568 |
| Total review comments | 7,550 | 7,550 |
| Mean | 1.80 | 4.82 |
| Standard deviation | 6.92 | 10.66 |
| Minimum | 0 | 1 |
| First quartile (Q1) | 0 | 1 |
| Median (Q2) | 0 | 2 |
| Third quartile (Q3) | 1 | 5 |
| 90th percentile | 4 | 11 |
| 95th percentile | 8 | 17.65 |
| 99th percentile | 24 | 39 |
| Maximum | 241 | 241 |
| Zero comments | 62.68% | 0% |

Standard deviation uses the same sample convention as before. Percentiles use linear interpolation.

The contrast between the 99th percentile of 24 comments and the maximum of 241 illustrates the extreme right skew.

## 4. Saved files

All figures are available as **300 DPI PNGs and scalable SVGs** suitable for the final report.

- [Updated visualization script](./visualize_comments.py)
- [Descriptive statistics CSV](./data/analysis/all/figures/descriptive_statistics.csv)
- [Grouped distribution CSV](./data/analysis/all/figures/comment_ranges.csv)
- [Concentration statistics CSV](./data/analysis/all/figures/concentration.csv)
- [Complete cumulative curve data](./data/analysis/all/figures/cumulative_shares.csv)
- [Report-ready captions and methodology](./data/analysis/all/figures/README.md)

All six visualization regression tests passed. I independently verified the percentages, percentile calculations and cumulative totals against the source CSV.

The previous sample results remain unchanged, and no hypothesis tests have been rerun.
````

## 497. Prompt

````text
The figures look good. I ran the entire test suite though and noticed that the H1, H2 and H3 modules are failing to import after the visualization changes

Looks like comment_axis was removed and the figure function has changed as well

Can you fix the compatibility issues without affecting the new distribution plots? Maybe separate the shared plotting utilities into their own module if that makes things cleaner

Also make sure the hypothesis visualizations will handle the much larger comment counts in the full dataset properly since we now have reports with up to 241 comments

Run the entire test suite and verify that all three hypothesis scripts actually work end to end using the previous 200 report sample. Don't overwrite the existing results

We'll run the full hypothesis analysis once everything is working
````

## 498. Assistant update

````text
I’ll reproduce the import failures, check how H1–H3 use the plotting helpers, and fix the shared code. I’ll run all three scripts against the original 200 reports in temporary folders and use synthetic data to check the 241-comment range without starting the full analysis.
````

## 499. Command · failed · exit 1

````text
pwd; git status --short; ls -la; cat review_analysis.py; cat analyze_h1.py; .venv/bin/python -m unittest discover -q
````

## 500. Command · completed · exit 0

````text
cat analyze_h2.py analyze_h3.py
````

## 501. Command · completed · exit 0

````text
cat visualize_comments.py; cat test_visualize_comments.py; ls -lh data/analysis/first_200/h*; rg 'visualize_comments|comment_axis|figure\(' *.py
````

## 502. Command · completed · exit 0

````text
find data/analysis data/validation -type f -exec shasum -a 256 {} + | sort
````

## 503. Command · completed · exit 0

````text
mktemp -d "${TMPDIR:-/tmp}/review-plot-check.XXXXXXXX"
````

## 504. Command · completed · exit 0

````text
cat test_analyze_h1.py; rg -n 'def test|import ' test_analyze_h{2,3}.py; .venv/bin/python -c 'import importlib.util;print(importlib.util.find_spec("pytest"))'; git diff --stat
````

## 505. Assistant update

````text
I reproduced all three import failures. The hypothesis scripts also expect a figure and an axes object together, while the distribution plots create their own axes. I’ll give those two layouts separate helpers and share the count scaling between them.
````

## 506. Command · completed · exit 0

````text
cat visualize_comments.py
````

## 507. File edit · completed

````text
add $PROJECT/review_plots.py
update $PROJECT/visualize_comments.py
````

## 508. Command · completed · exit 0

````text
head -35 visualize_comments.py; sed -n '65,88p;135,169p' visualize_comments.py; head -95 review_plots.py
````

## 509. File edit · completed

````text
update $PROJECT/analyze_h3.py
update $PROJECT/analyze_h1.py
update $PROJECT/analyze_h2.py
update $PROJECT/visualize_comments.py
update $PROJECT/review_analysis.py
````

## 510. Command · completed · exit 0

````text
.venv/bin/python -m unittest discover -q
````

## 511. Command · completed · exit 0

````text
set -e
dest="$TMPDIR//review-plot-check.CedmPAej/first_run"
mkdir "$dest"
for i in 1 2 3; do
  .venv/bin/python "analyze_h$i.py" --csv data/analysis/first_200/analysis_dataset.csv --output-dir "$dest/h$i" > "$dest/h$i.log"
  tail -1 "$dest/h$i.log"
  for file in "$dest"/h$i/*.csv; do
     cmp "$file" "data/analysis/first_200/h$i/$(basename "$file")"
  done
done
.venv/bin/python visualize_comments.py --csv data/analysis/all/report_counts.csv --output-dir "$dest/distributions" > "$dest/distributions.log"
for file in "$dest"/distributions/*.{csv,png}; do cmp "$file" "data/analysis/all/figures/$(basename "$file")"; done
echo 'All statistical CSVs and distribution PNG and CSV files match.'

````

## 512. Assistant update

````text
All 62 existing tests pass. H1, H2 and H3 also ran end to end on the 200-report sample, and all 12 generated CSVs matched the saved results byte for byte. The five distribution PNGs matched too. I’ll now check the layouts with synthetic data up to 241 comments and add regression tests for the plotting calls.
````

## 513. Command · completed · exit 0

````text
cd "$TMPDIR//review-plot-check.CedmPAej/first_run" && mkdir -p previews && for png in h1/size_scatter h1/size_boxplot h2/patch_set_scatter h2/patch_set_boxplot h2/first_feedback h3/post_ci_boxplot h3/feedback_rates; do sips -Z 930 "$png.png" --out "previews/$(basename "$png").png" >/dev/null; done
````

## 514. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/size_scatter.png
````

## 515. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/size_boxplot.png
````

## 516. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/patch_set_scatter.png
````

## 517. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/patch_set_boxplot.png
````

## 518. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/first_feedback.png
````

## 519. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/post_ci_boxplot.png
````

## 520. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/first_run/previews/feedback_rates.png
````

## 521. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import analyze_h1 as h1, analyze_h2 as h2, analyze_h3 as h3
from review_analysis import group_summary, box_plot
from review_plots import METRIC
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
sns.set_theme(style="white",font="DejaVu Sans")
rng=np.random.default_rng(78)
n=4202
sizes=np.clip(np.round(rng.lognormal(3.45,2.1,n)),0,225162).astype(int)
counts=np.minimum(rng.zipf(2,n)-1,88)
patches=np.minimum(rng.zipf(2.15,n),67)
counts[:6]=[0,241,173,115,241,0]
sizes[:6]=[0,0,225162,30,250,225162]
patches[:6]=[1,1,19,20,72,72]
reports=pd.DataFrame({h1.SIZE:sizes, METRIC:counts,h2.PATCHES:patches,h3.CI:np.where(rng.random(n)>.4,"FAILED","PASSED"),h3.POST:counts})
reports['size_group']=pd.cut(sizes,h1.EDGES,labels=h1.LABELS,right=False)
reports[h2.GROUP]=pd.cut(patches,h2.EDGES,labels=h2.LABELS,right=False)
reports['first_review_timing']=rng.choice([*h2.TIMING_LABELS,"unknown"],size=n)
label,period='Synthetic test / 4,202 reports','   /   SIMULATED DATA'
s3=group_summary(reports,h3.CI,metric=h3.POST)
s3['feedback_percent_low95']=s3.feedback_percent-2
s3['feedback_percent_high95']=s3.feedback_percent+2
charts=[
 ("size_scatter",h1.scatter_plot(reports,0,label,period)),
 ("size_boxplot",h1.box_plot(reports,h1.group_summary(reports),label,period)),
 ("patch_scatter",h2.scatter_plot(reports,0,label,period)),
 ("patch_boxplot",box_plot(reports,group_summary(reports,h2.GROUP),label,period,title="Review comments by patch set count",unit='patch set')),
 ("timing",h2.timing_plot(reports,label,period)),
 ("post_boxplot",box_plot(reports,s3,label,period,title="Review comments after the first CI result",unit='',metric=h3.POST,xlabel="Post-CI review comments per report")),
 ("rates",h3.rate_plot(s3,label,period,0))
]
folder=Path("$TMPDIR//review-plot-check.CedmPAej") / "synthetic"
folder.mkdir(exist_ok=True)
for name,fig in charts:
 fig.canvas.draw()
 ren=fig.canvas.get_renderer()
 ax=fig.axes[0]
 print(name,'limits',ax.get_xlim(),ax.get_ylim())
 for text in [*fig.texts,*ax.texts,*ax.get_xticklabels(),*ax.get_yticklabels(),ax.yaxis.label,ax.xaxis.label]:
  b=text.get_window_extent(ren)
  if b.x0<0 or b.y0<0 or b.x1>fig.bbox.width or b.y1>fig.bbox.height: print('outside',text.get_text())
 for labels in [ax.get_xticklabels(),ax.get_yticklabels()]:
  for t1,t2 in zip(labels,labels[1:]):
   if t1.get_window_extent(ren).overlaps(t2.get_window_extent(ren)):print('overlap',t1.get_text(),t2.get_text())
 fig.savefig(folder/(name+".png"),dpi=90)
 plt.close(fig)

PY
````

## 522. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/size_scatter.png
````

## 523. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/size_boxplot.png
````

## 524. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/patch_scatter.png
````

## 525. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/timing.png
````

## 526. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/post_boxplot.png
````

## 527. Command · completed · exit 0

````text
git diff -- analyze_h1.py analyze_h2.py analyze_h3.py review_analysis.py; cat review_plots.py
````

## 528. File edit · completed

````text
update $PROJECT/analyze_h1.py
update $PROJECT/review_plots.py
````

## 529. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import analyze_h1 as h1, analyze_h2 as h2, analyze_h3 as h3
from review_analysis import group_summary, box_plot
from review_plots import METRIC
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
sns.set_theme(style="white",font="DejaVu Sans")
rng=np.random.default_rng(78)
n=4202
sizes=np.clip(np.round(rng.lognormal(3.45,2.1,n)),0,225162).astype(int)
counts=np.minimum(rng.zipf(2,n)-1,88)
patches=np.minimum(rng.zipf(2.15,n),67)
counts[:6]=[0,241,173,115,241,0]
sizes[:6]=[0,0,225162,30,250,225162]
patches[:6]=[1,1,19,20,72,72]
reports=pd.DataFrame({h1.SIZE:sizes, METRIC:counts,h2.PATCHES:patches,h3.CI:np.where(rng.random(n)>.4,"FAILED","PASSED"),h3.POST:counts})
reports['size_group']=pd.cut(sizes,h1.EDGES,labels=h1.LABELS,right=False)
reports[h2.GROUP]=pd.cut(patches,h2.EDGES,labels=h2.LABELS,right=False)
reports['first_review_timing']=rng.choice([*h2.TIMING_LABELS,"unknown"],size=n)
label,period='Synthetic test / 4,202 reports','   /   SIMULATED DATA'
s3=group_summary(reports,h3.CI,metric=h3.POST)
s3['feedback_percent_low95']=s3.feedback_percent-2
s3['feedback_percent_high95']=s3.feedback_percent+2
charts=[
 ("size_scatter",h1.scatter_plot(reports,0,label,period)),
 ("size_boxplot",h1.box_plot(reports,h1.group_summary(reports),label,period)),
 ("patch_scatter",h2.scatter_plot(reports,0,label,period)),
 ("patch_boxplot",box_plot(reports,group_summary(reports,h2.GROUP),label,period,title="Review comments by patch set count",unit='patch set')),
 ("timing",h2.timing_plot(reports,label,period)),
 ("post_boxplot",box_plot(reports,s3,label,period,title="Review comments after the first CI result",unit='',metric=h3.POST,xlabel="Post-CI review comments per report")),
 ("rates",h3.rate_plot(s3,label,period,0))
]
folder=Path("$TMPDIR//review-plot-check.CedmPAej") / "synthetic"
folder.mkdir(exist_ok=True)
for name,fig in charts:
 fig.canvas.draw()
 ren=fig.canvas.get_renderer()
 ax=fig.axes[0]
 print(name,'limits',ax.get_xlim(),ax.get_ylim())
 for text in [*fig.texts,*ax.texts,*ax.get_xticklabels(),*ax.get_yticklabels(),ax.yaxis.label,ax.xaxis.label]:
  b=text.get_window_extent(ren)
  if b.x0<0 or b.y0<0 or b.x1>fig.bbox.width or b.y1>fig.bbox.height: print('outside',text.get_text())
 for labels in [ax.get_xticklabels(),ax.get_yticklabels()]:
  for t1,t2 in zip(labels,labels[1:]):
   if t1.get_window_extent(ren).overlaps(t2.get_window_extent(ren)):print('overlap',t1.get_text(),t2.get_text())
 fig.savefig(folder/(name+".png"),dpi=90)
 plt.close(fig)

PY
````

## 530. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/size_scatter.png
````

## 531. Image inspected

````text
file://$TMPDIR/review-plot-check.CedmPAej/synthetic/patch_scatter.png
````

## 532. File edit · completed

````text
add $PROJECT/test_hypothesis_plots.py
````

## 533. Command · completed · exit 0

````text
.venv/bin/python -m unittest discover -q; git diff --check; git status --short
````

## 534. Command · completed · exit 0

````text
git status --short && git diff --check && .venv/bin/python -m unittest discover -q
````

## 535. Assistant update

````text
The synthetic run exposed overlapping H1 labels at 100,000 and 200,000 changed lines. I shortened those labels and checked all seven chart layouts again. I’ll finish by rerunning the suite and comparing the fresh outputs with the saved files.
````

## 536. Command · completed · exit 0

````text
cat review_plots.py test_hypothesis_plots.py; git diff --stat
````

## 537. Command · completed · exit 0

````text
set -e
dest="$TMPDIR//review-plot-check.CedmPAej/final_run"
mkdir "$dest"
for i in 1 2 3; do
  .venv/bin/python "analyze_h$i.py" --csv data/analysis/first_200/analysis_dataset.csv --output-dir "$dest/h$i" > "$dest/h$i.log"
  tail -1 "$dest/h$i.log"
  for file in "$dest"/h$i/*.csv; do
     cmp "$file" "data/analysis/first_200/h$i/$(basename "$file")"
  done
done
.venv/bin/python visualize_comments.py --csv data/analysis/all/report_counts.csv --output-dir "$dest/distributions" > "$dest/distributions.log"
for file in "$dest"/distributions/*.{csv,png}; do cmp "$file" "data/analysis/all/figures/$(basename "$file")"; done
echo 'All statistical CSVs and distribution PNG and CSV files match.'

````

## 538. Command · completed · exit 0

````text
git diff -- analyze_h1.py analyze_h2.py analyze_h3.py review_analysis.py
````

## 539. Command · completed · exit 0

````text
find data/analysis data/validation -type f -exec shasum -a 256 {} + | sort
````

## 540. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
from PIL import Image
import re
from collections import Counter
dest=Path("$TMPDIR//review-plot-check.CedmPAej/final_run")
def svg(path):
    s=re.sub('<dc:date>[^<]+', '<dc:date>', path.read_text())
    for i,code in enumerate(re.findall(r'id="([mp][0-9a-f]{10})"',s)):
        s=s.replace(code, f"ID{i}")
    return s
for sub in ("h1","h2","h3","distributions"):
    files=list((dest/sub).iterdir())
    print(sub,Counter(f.suffix for f in files))
    for file in files:
        if file.suffix=='.png':
            with Image.open(file) as im:
                im.verify()
        elif sub=='distributions' and file.suffix=='.svg':
            print(file.name,svg(file)==svg(Path('data/analysis/all/figures')/file.name))
        elif file.suffix=='.csv':
            prior=Path('data/analysis/all/figures') if sub=='distributions' else Path('data/analysis/first_200')/sub
            assert file.read_bytes()==(prior/file.name).read_bytes()
PY
git diff --check
````

## 541. Assistant reply

````text
Fixed the compatibility issues across H1, H2 and H3. **All 66 tests pass**, including four new plotting regression tests.

### Changes made

- Extracted shared plotting utilities into [review_plots.py](./review_plots.py), separating hypothesis chart layouts from distribution chart layouts.
- Restored `comment_axis` functionality with automatic logarithmic scaling above 20 comments, preserving zero values and all outliers.
- Improved scatter plot readability and handling of overlapping box plot outliers.
- Added [regression tests](./test_hypothesis_plots.py) covering large comment counts and chart rendering.

The statistical calculations remain unchanged.

### End-to-end verification

Ran all three hypothesis scripts against the original 200-report sample in temporary directories.

| Analysis | CSVs verified | Figures generated | Result |
|---|---:|---:|---|
| H1 | 2 | 2 | Passed |
| H2 | 5 | 3 | Passed |
| H3 | 5 | 2 | Passed |
| **Total** | **12** | **7** | **Passed** |

All 12 CSVs matched the original results byte for byte.

### Full-dataset readiness

I also tested all seven hypothesis charts using 4,202 synthetic reports with up to 241 comments and 72 patch sets. They rendered successfully without overlapping tick labels.

All five existing distribution PNGs reproduced identically, and checksums confirmed that all 128 existing analysis and validation files remain untouched.

**The full hypothesis analysis has not been run yet.** Everything is ready for that next step.
````

## 542. Prompt

````text
Alright lets run H1 on the complete dataset now

I'm curious to see whether we still get that weak positive correlation between change size and review comments and if it disappears again when we exclude changes smaller than 10 lines

Keep the original methodology and size groups so we can compare the results with our initial sample

Also interesting that 4 of the top 10 most discussed reports are specification changes. Can you investigate whether those are influencing the results? Maybe run an additional sensitivity analysis excluding specification projects and compare

Look into some actual reports that support and contradict the hypothesis. Try to find comparable cases within the same project where possible and read through the discussions to understand what actually generated the feedback

Generate the final figures and save the findings separately. Keep all outliers in the main analysis and don't run H2 or H3 yet
````

## 543. Assistant update

````text
I’ll check the original H1 method and size groups, then run it on all 4,202 reports in a separate results folder. I’ll also inspect the project names before defining the specification exclusion and read the discussions for comparable cases.
````

## 544. Command · completed · exit 0

````text
pwd; git status --short; ls -la; ls -l data/analysis/{first_200,first_200/h1,all}; cat analyze_h1.py review_analysis.py; head -2 data/analysis/all/analysis_dataset.csv; head -2 data/analysis/all/classified_comments.csv; cat data/analysis/first_200/h1/*.csv
````

## 545. Command · completed · exit 0

````text
cat data/analysis/first_200/h1/findings.md; cat data/analysis/all/summary.md; cat data/analysis/all/checksums.sha256; ls data | head; cat .gitignore
````

## 546. Command · completed · exit 0

````text
find data/analysis data/validation -type f -exec shasum -a 256 {} + | sort
````

## 547. Command · completed · exit 0

````text
set -e
(cd data/analysis/all && shasum -a 256 -c checksums.sha256 | grep -v 'audit/' )
.venv/bin/python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv --output-dir data/analysis/all/h1
````

## 548. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
print(sorted(p for p in r.project.unique() if any(s in p.lower() for s in ['spec','design','blueprint','proposal','architec','rfcs','/api-','/doc'])))
print(r[spec].groupby("project")[M].agg(['size','sum','max','median']))
print('other projects including spec in subject') 
print(r[~spec & r.subject.str.contains(r'\bspecs?\b|specification',case=False)].groupby('project').size().sort_values(ascending=False).to_string())
tbl(r.nlargest(11,M))
for f in [r,r[~spec],r[spec]]:
 print('total',len(f),f[M].sum(),f[M].mean(),(f[M]>0).mean(),f[S].median())
 print(h.group_summary(f).to_string());print(h.spearman(f),h.spearman(f[f[S]>=10]))
tbl(r[(r[S]<10)].nlargest(14,M))
tbl(r.nlargest(8,S))
PY
````

## 549. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
tbl(r[spec].sort_values('project'))
for project in ['starlingx/openstack-armada-app','openstack/mistral','openstack/nova']:
 k=r[(r.project==project)&(r.status=='MERGED')&(r.branch=='master')].sort_values(S)
 print(project,len(k))
 if len(k)>28: k=pd.concat([k.head(3),k.nlargest(5,M),k[(k[M]==0)&(k[S]>=180)].head(4),k.tail(3)]).drop_duplicates()
 tbl(k)
print('top 10',r.nlargest(10,M).loc[spec,M].sum())
print('old matches',r.head(200)[['change_number',M,S]].equals(h.load_data(Path('data/analysis/first_200/analysis_dataset.csv'))[['change_number',M,S]]))
print((r[S]==0).sum(),r[M].max(),r[M].median(),r[spec].shape,r[spec].project.nunique())
PY
````

## 550. Command · completed · exit 0

````text
mktemp -d -t h1-november
````

## 551. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())
inspect(1014016)
print(r.groupby(r[S]>=10)[M].agg(['size','sum','median','mean',lambda s: (s>0).mean()]))
print('tied sample')
print(r[r.project=='starlingx/openstack-armada-app'][['change_number','subject',S,M,'uncertain_count','branch','status']].sort_values(S).to_string(index=False))
print(r[spec][['change_number','subject',M,'reviewer_reply_count','review_thread_count','author_comment_count','uncertain_count']].nlargest(8,M).to_string(index=False))
PY
````

## 552. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())
sel=[1014016,1014795,1012567,1009873,1016483,1013430,1017388,1008081,975635,1006205,970214,1012696,1005750,1012283,1012835,1017562,1008862,999978]
import csv
csv.field_size_limit(10000000)
recs={c:[] for c in sel}
with (d/'classified_comments.csv').open() as stream:
 for row in csv.DictReader(stream):
    cid=int(row["change_number"])
    if cid in recs: recs[cid].append(row)
for cid,rows in recs.items():
 raw=json.loads(Path(f'data/{cid}.json').read_text())
 posts=raw['detail']['messages']+sum(raw['comments'].values(),[])
 assert len(rows)==len(posts)
 byid={p['id']:p['message'] for p in posts}
 for row in rows: assert row['raw_text']==byid[row['record_id']]
 (tmp/f'{cid}.json').write_text(json.dumps(sorted(rows,key=lambda p:p['timestamp_utc'])))
print(r[r.change_number.isin(sel)][['change_number','insertions','deletions',M,'review_thread_count','reviewer_reply_count','unique_reviewer_count','author_comment_count','uncertain_count','raw_comment_count','vote_only_count']].to_string(index=False))
PY
````

## 553. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
show(1014795,1012567,1009873,1016483,1013430,1017388,lim=900,hide=('bot','system','summary'))
PY
````

## 554. Assistant update

````text
The full-month correlation is 0.234, close to the sample’s 0.244. For changes of at least 10 lines, it falls to 0.150 instead of disappearing. I found 35 reports in 12 projects ending in `-specs`. I’ll use that project-level rule for the sensitivity check and show how it affects both the correlation and the group averages.
````

## 555. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
show(1014016,inc=True,lim=420)
PY
````

## 556. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
show(1014016,idx=[118,119,120,121,122,123,127,145,146,158,159,170,176,177,178],lim=1100)
show(1017562,1008862,lim=700)
for cid in [1008081,975635,1006205,970214]:
 d1=[p for p in records(cid) if p['decision']=='included']
 print(cid,Counter(p['file_path'].split('/')[-1] for p in d1),Counter(p['patch_set'] for p in d1))
 print('top threads',Counter(p['thread_root_id'] for p in d1).most_common(5))
 show(cid,idx=[i for i,p in enumerate(records(cid)) if p['decision']=='included' and len(p['clean_text'])>95][::max(1,len(d1)//14)][:7],lim=290)

PY
````

## 557. Command · completed · exit 0

````text
for f in data/analysis/all/h1/*png; do sips -Z 1100 "$f" --out "$TMPDIR/h1-november.hTtGOl7AwU/$(basename "$f")" >/dev/null; done
````

## 558. Image inspected

````text
file://$TMPDIR/h1-november.hTtGOl7AwU/size_scatter.png
````

## 559. Image inspected

````text
file://$TMPDIR/h1-november.hTtGOl7AwU/size_boxplot.png
````

## 560. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
for cid in [1008081,975635]:
 rows=records(cid)
 roots=Counter(p['thread_root_id'] for p in rows if p['decision']=='included').most_common(1)
 print(roots)
 show(cid,idx=[i for i,p in enumerate(rows) if p['thread_root_id']==roots[0][0]],lim=370)
for cid in (1009873,1017388,1014795,1014016,1012567,1016483,1013430,1017562,1008862,1008081,975635,1006205,970214):
 row=r.set_index('change_number').loc[cid]
 print(cid,row.closed_utc[:10],row.url,records(cid)[0]['owner_id'],row['data_quality_flags'],row['latest_patch_set_number'])
print('spec share 200+',839/4111,23/836,'share top 10',523/984,'all',861/7550,'share of all r',35/4202)
print('comments per pos by group')
print(r[r[M]>0].groupby('size_group',observed=True)[M].agg(['size','mean','median']))
print('excl spec');print(r[~spec & (r[M]>0)].groupby('size_group',observed=True)[M].agg(['size','mean','median']))
print('share',(4111/836-3272/813)/(4111/836))
print('spec sample',r.head(200).loc[spec].shape)
PY
````

## 561. Command · completed · exit 0

````text
cat test_analyze_h1.py; cat data/analysis/all/h1/*.csv; grep -n 'figure(\|style_axes(\|add_axes(\|legend(' visualize_comments.py
````

## 562. Assistant update

````text
The specification projects account for 0.83% of reports and 11.4% of comments. Excluding them changes ρ only slightly, from 0.234 to 0.226, but lowers the 200+ group mean from 4.92 to 4.02. I’ll save that comparison alongside the main plots and make it reproducible with an optional H1 flag.
````

## 563. File edit · completed

````text
update $PROJECT/analyze_h1.py
````

## 564. Command · completed · exit 0

````text
set -e
.venv/bin/python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv --spec-sensitivity 
sips -Z 1200 data/analysis/all/h1/spec_sensitivity.png --out "$TMPDIR/h1-november.hTtGOl7AwU/spec_sensitivity.png" >/dev/null
````

## 565. Image inspected

````text
file://$TMPDIR/h1-november.hTtGOl7AwU/spec_sensitivity.png
````

## 566. Command · completed · exit 0

````text
cat data/analysis/all/h1/sensitivity*.csv; head data/analysis/all/h1/spec_reports.csv
````

## 567. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
for cid in [1017562,970214,1008862]:
 rr=r.set_index('change_number').loc[cid]
 print(cid,rr.closed_utc,rr.created_utc)
 for i,p in enumerate(records(cid)):
    if p['timestamp_utc']>rr.closed_utc and p['category'] in ['author','review']:
        print(i, p['category'],p['timestamp_utc'],p['clean_text'][:130])
show(999978,inc=True,lim=225)
show(970214,idx=[9,12,18,40],lim=1050)
show(1006205,has="retry|interrupted|rollback",lim=480)
for cid,idx in [(1008081,[63,223,306,331]),(975635,[103,136,142]),(1014795,[8,13]),(1014016,[118,122,145,170,177]),(1012567,[12]),(1009873,[25,30,32,40]),(1017562,[13,23,25]),(1008862,[30,39]),(970214,[9,18]),(1006205,[76])]:
 p=records(cid)
 print(cid,*[(i,p[i]['record_id'],p[i]['source']) for i in idx])
PY
````

## 568. File edit · completed

````text
update $PROJECT/test_analyze_h1.py
````

## 569. Command · completed · exit 0

````text
.venv/bin/python -m unittest test_analyze_h1 -v; git diff --check; git status --short
````

## 570. File edit · completed

````text
update $PROJECT/analyze_h1.py
````

## 571. Command · completed · exit 0

````text
.venv/bin/python -m unittest test_analyze_h1 -q 
.venv/bin/python analyze_h1.py --csv data/analysis/first_200/analysis_dataset.csv --output-dir '$TMPDIR/h1-november.hTtGOl7AwU/sample' --spec-sensitivity >/dev/null && for f in size_groups.csv correlation.csv; do cmp data/analysis/first_200/h1/"$f" '$TMPDIR/h1-november.hTtGOl7AwU/sample/'"$f"; done; wc -l '$TMPDIR/h1-november.hTtGOl7AwU/sample/spec_reports.csv'
````

## 572. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
for i,p in enumerate(records(999978)):
 if p['category']=='author' or i in [9,10,37,50]: print(i,p['record_id'],p['patch_set'],p['clean_text'][:340])
print('raw',r.loc[r.change_number.isin([1008862,999978,1017562,1013430]),['change_number','created_utc','closed_utc','insertions','deletions','project','status','url','branch']].to_string(index=False))
print('total', len(r), r[S].max(),r[M].sum())
print(abs(h.spearman(r)[0]-h.spearman(r[~spec])[0]),abs(h.spearman(r[r[S]>=10])[0]-h.spearman(r[(~spec)&(r[S]>=10)])[0]))
print('no specs',sum((~spec)&r[M].gt(0)))
print('sample groups',h.group_summary(r.head(200)).to_string())
PY
````

## 573. Assistant update

````text
I found a useful comparison in StarlingX. Two merged changes were just one line apart in size, yet received 5 and 65 counted comments. The longer discussion included a redesign and repeated comments after a rebase. I’ll document both, since the count measures posts and some posts revisit the same issue.
````

## 574. Command · completed · exit 0

````text
set -e
out="$TMPDIR/h1-november.hTtGOl7AwU/reproduction"
.venv/bin/python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv --spec-sensitivity --output-dir "$out"
for f in "$out"/*; do cmp "$f" "data/analysis/all/h1/$(basename "$f")"; done
echo "All generated H1 CSVs and figures match."
git diff --check
````

## 575. File edit · completed

````text
add $PROJECT/data/analysis/all/h1/findings.md
````

## 576. Assistant update

````text
The three figures and five CSVs reproduced byte for byte in a second run. I’m checking the case-study links against the downloaded discussions and verifying that the earlier sample and validation files are unchanged.
````

## 577. Command · completed · exit 0

````text
find data/analysis data/validation -type f ! -path 'data/analysis/all/h1/*' -exec shasum -a 256 {} + | sort
````

## 578. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import pandas as pd, numpy as np
from pathlib import Path
import analyze_h1 as h
d=Path('data/analysis/all')
r=h.load_data(d/'analysis_dataset.csv')
M=h.METRIC
S=h.SIZE
spec=r.project.str.endswith('-specs')
def tbl(f,n=64):
    print(f[['change_number','project','branch','status',S,M,'unique_reviewer_count','latest_patch_set_number','subject']].rename(columns={'change_number':'id','total_lines_changed':'size','review_comment_count':'cnt','unique_reviewer_count':'rev','latest_patch_set_number':'ps'}).assign(subject=f.subject.str[:n]).to_string(index=False))
import json
tmp=Path('$TMPDIR/h1-november.hTtGOl7AwU')
def inspect(id):
 data=json.loads(Path(f'data/{id}.json').read_text())
 print(data.keys(),data.get('detail',{}).keys())

def records(cid):
 return json.loads((tmp/f'{cid}.json').read_text())
from collections import Counter
def show(*cids,inc=False,lim=700,raw=False,has=None,idx=None,hide=('summary','system','bot','vote_only','acknowledgement')):
 for cid in cids:
    data=records(cid)
    print(cid,Counter(p['category'] for p in data))
    for i,p in enumerate(data):
        if inc and p['decision']!='included':continue
        if p['category'] in hide:continue
        txt=' '.join((p['raw_text'] if raw else (p['clean_text'] or p['raw_text'])).split())
        if has and not __import__('re').search(has,txt,__import__('re').I):continue
        if idx and i not in idx:continue
        print(i,p['patch_set'],p['author_name'].split()[0] if p['author_name'] else '-',p['category'] if p['decision']!='included' else '+',p['file_path'].split('/')[-1][:18],p['line'],txt[:lim])
from PIL import Image
import re
dest=d/'h1'
report=(dest/'findings.md').read_text()
urls=re.findall(r'\]\(([^)]+)\)',report)
comments=0
cases=set()
for u in urls:
 if u.startswith("https://"):
    row=re.match(r'^https://review\.opendev\.org/c/([^+]+)/\+/(\d+)(?:/comment/([^/]+)/)?$', u)
    assert row,u
    project,cid,post=row.groups()
    raw=json.loads(Path(f'data/{cid}.json').read_text())
    assert raw['detail']['project']==project
    assert raw['detail']['status']=='MERGED' and raw['detail']['branch']=='master'
    cases.add(int(cid))
    if post:
        assert post in {c['id'] for lst in raw['comments'].values() for c in lst}, (cid,post)
        comments+=1
 else:
    assert (dest/u).is_file(),u
print('All links match local files or raw records.',len(urls),'links',len(cases),'cases',comments,'comment anchors')
for f in dest.glob("*.png"):
 with Image.open(f) as img:
    print(f.name,img.size,img.info['dpi'])
    img.verify()
print('Checking saved numbers independently')
corr=pd.read_csv(dest/'sensitivity.csv')
detail=pd.read_csv(dest/'spec_reports.csv')
grp=pd.read_csv(dest/'sensitivity_groups.csv')
assert len(r)==4202 and len(detail)==35 and detail.project.nunique()==12 and set(r[spec].change_number)==set(detail.change_number)
assert detail.loc[detail.rank_by_comments<=10,M].sum()==523
assert len(r.nlargest(10,M))==10 and r.nlargest(10,M)[M].sum()==984
for row in corr.itertuples():
 sub=r if row.scope=='all_projects' else r[~spec]
 sub=sub[sub[S]>=row.minimum_lines]
 rho=sub[S].rank().corr(sub[M].rank())
 assert abs(row.spearman_rho-rho)<1e-9
 assert (row.reports,row.total_comments)==(len(sub),sub[M].sum())
 print(row.scope,row.minimum_lines,len(sub),round(rho,8))
for f,scope in [(r,'all_projects'),(r[~spec],'excluding_specs'),(r[spec],'specs_only')]:
 table=grp.loc[grp.scope==scope]
 assert table.reports.sum()==len(f)
 assert table.total_comments.sum()==f[M].sum()
 for row in table.itertuples():
    sub=f.loc[f.size_group==row.size_group,M]
    assert row.reports==len(sub)
    assert row.total_comments==sub.sum()
    assert row.with_feedback==sum(sub>0)
    assert np.allclose([row.mean,row.median,row.feedback_percent,row.mean_if_feedback,row.median_if_feedback],[sub.mean(),sub.median(),100*(sub>0).mean(),sub[sub>0].mean(),sub[sub>0].median()])
print('All groups verified')
print('primary dataset',r.status.value_counts().to_dict(), 'cases summary')
print(r.loc[r.change_number.isin(cases),['change_number','project',S,M,'reviewer_reply_count']].to_string(index=False))
print('report length',len(report.split()))
PY
````

## 579. Command · completed · exit 0

````text
git diff --stat; git diff --check; ls -lh data/analysis/all/h1; git status --short; cat data/analysis/all/h1/sensitivity.csv; .venv/bin/python -m unittest test_analyze_h1 -q
````

## 580. Assistant reply

````text
## H1 — Full dataset results

**The weak positive correlation persists across all 4,202 reports.** Interestingly, excluding changes smaller than 10 lines weakens the association, but it no longer disappears.

### 1. Spearman’s correlation

| Dataset | All changes | 10+ lines |
|---|---:|---:|
| Initial 200 reports | 0.244 | −0.005 |
| **Full dataset** | **0.234** | **0.150** |
| Excluding specification projects | 0.226 | 0.138 |

The full-dataset correlation has a two-sided permutation **p-value of 0.00001**, using the original 99,999 permutations and fixed seed.

This provides statistical evidence of a weak positive association. It does not establish causation.

### 2. Comparison by change size

| Lines changed | Reports | Mean | Median | Received feedback |
|---|---:|---:|---:|---:|
| 0–9 | 1,391 | 0.47 | 0 | 26.7% |
| 10–49 | 1,005 | 0.94 | 0 | 36.4% |
| 50–99 | 505 | 1.74 | 0 | 45.9% |
| 100–199 | 465 | 2.07 | 0 | 45.2% |
| 200+ | 836 | 4.92 | 0 | 46.5% |
| **Overall** | **4,202** | **1.80** | **0** | **37.3%** |

The most interesting finding is that **the probability of receiving feedback levels off around 50 lines**, while the average number of comments continues increasing.

Among reports that actually received feedback, the mean increases from 3.79 comments for 50–99 lines to 10.57 for 200+ lines.

### 3. Are specification changes influencing the results?

I identified specification projects using repository names ending in `-specs`.

- **35 reports** across 12 projects, representing 0.83% of the dataset.
- **861 comments**, representing 11.4% of all review comments.
- Four specification reports contributed 53.2% of the comments among the top ten most discussed reports.

| Metric | All projects | Excluding specs |
|---|---:|---:|
| Reports | 4,202 | 4,167 |
| Spearman’s ρ | 0.234 | 0.226 |
| 200+ lines mean | 4.92 | 4.02 |
| 200+ lines receiving feedback | 46.5% | 45.4% |

Specification projects noticeably increase the mean for large changes, but have relatively little influence on the overall rank correlation.

![Specification sensitivity analysis](./data/analysis/all/h1/spec_sensitivity.png)

### 4. What actually generated the feedback?

I examined the downloaded discussions for 13 reports, including all four highly discussed specifications.

#### Supporting H1 — Same project, same author

| StarlingX OpenStack Armada | Lines | Comments |
|---|---:|---:|
| [1014795](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014795) — Masakari replica placement | 4 | 4 |
| [1014016](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1014016) — Automatic failover segment creation | 417 | 65 |

The smaller change prompted questions about pod recovery during controller failures.

The larger change involved concurrency, retries, error handling and host registration. A reviewer challenged the architecture, leading the author to redesign the implementation around a Helm bootstrap job.

There is also a classification limitation here. Some comments were repeated following a rebase, and the frozen classifier counted them. I retained them in the analysis.

#### Contradicting H1 — Almost identical change sizes

Within that same project, [1012567](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1012567) added **416 lines** of test fixtures but received only **5 comments**. Reviewers mainly discussed outdated design references and documentation.

That is a difference of 60 comments between changes just one line apart.

#### Contradicting H1 — Small change, significant consequences

[1009873](https://review.opendev.org/c/starlingx/openstack-armada-app/+/1009873) changed **one line** and received **10 comments** from four reviewers.

The discussion concerned whether orphaned virtual machines should be automatically destroyed, potentially losing their attached volumes, or left running, potentially consuming resources indefinitely.

The operational consequences generated considerable discussion despite the tiny diff.

#### The largest change

[Mistral 1013430](https://review.opendev.org/c/openstack/mistral/+/1013430) deleted **225,162 lines** of dead code and received **zero qualifying comments**. It did receive approval.

#### Why specifications attract discussion

[Nova specification 1008081](https://review.opendev.org/c/openstack/nova-specs/+/1008081) received 241 comments across 560 lines. A single discussion thread contained 21 counted reviewer posts debating API compatibility and migration fallback strategies.

This illustrates how one architectural decision can generate substantial discussion independently of document length.

### 5. Final figures and findings

All three figures were generated at 300 DPI.

- [Scatter plot](./data/analysis/all/h1/size_scatter.png)
- [Size-group box plot](./data/analysis/all/h1/size_boxplot.png)
- [Specification sensitivity comparison](./data/analysis/all/h1/spec_sensitivity.png)
- [Complete findings and case studies](./data/analysis/all/h1/findings.md)
- [Correlation results](./data/analysis/all/h1/correlation.csv)
- [Group statistics](./data/analysis/all/h1/size_groups.csv)
- [Sensitivity results](./data/analysis/all/h1/sensitivity.csv)

### Conclusion

**H1 receives limited support.** Larger changes tend to receive more written review comments, and the association remains after excluding both very small changes and specification projects. However, change size alone appears to be a weak predictor of discussion volume.

The case studies suggest that architectural complexity, operational consequences and the nature of the work are also important considerations. Review feedback itself can influence the final diff size.

All seven H1 tests pass. The original sample results, classifier and existing analysis files remain unchanged. All outliers were retained, and H2 and H3 have been left untouched.
````

## 581. Prompt

````text
Interesting that the correlation still exists after excluding smaller changes this time. The comparison between those 416 and 417 line changes is definitely worth keeping for the report

Lets move on to H2 using all 4202 reports now

Keep the same methodology and patch set groups from our initial analysis. I'm particularly interested in whether the drop in average comments for reports with 5+ patch sets still exists with the larger dataset

Run the timeline analysis again and investigate the reverse causality aspect. How often does feedback precede revisions and how often are revisions happening without any recorded feedback?

Also check whether the relationship holds separately for merged and abandoned reports. Since we found that some abandoned reports are several years old they might be influencing the results

Find some good case studies showing both directions of the relationship and cases where multiple revisions were driven by CI failures, rebases or other factors

Generate the final figures and save the findings. Keep the original sample results untouched and leave H3 for later
````

## 582. Assistant update

````text
I’ll check the original H2 groups and timing rules, then run them on all 4,202 reports in a new folder. I’ll also split the results by status, check how older abandoned reports affect them, and read the discussions behind selected revision histories.
````

## 583. Command · completed · exit 0

````text
git status --short; ls data/analysis/all; cat analyze_h2.py; cat data/analysis/first_200/h2/findings.md; ls -lh data/analysis/first_200/h2; cat test_analyze_h2.py
````

## 584. Command · completed · exit 0

````text
find data/analysis data/validation -type f -exec shasum -a 256 {} + | sort
````

## 585. Command · completed · exit 0

````text
mktemp -d -t review-h2
````

## 586. Command · completed · exit 0

````text
set -e
cat data/analysis/first_200/h2/{correlation,patch_set_groups,timing_summary}.csv
head -55 prepare_dataset.py
(cd data/analysis/all && shasum -a 256 -c checksums.sha256 | grep -v audit)
.venv/bin/python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv
cat data/analysis/all/h2/timing_summary.csv
````

## 587. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
print('upload counts',r[P].sum(),t.uploads_found.sum())
print(bad.groupby(['timing_issue','status']).agg(reports=('change_number','size'),expected=(P,'sum'),found=('uploads_found','sum'),reviews=(M,'sum')))
print(Counter(bad[P]-bad.uploads_found))
tbl(bad)
for c in bad.change_number.head(4):
 print(c)
 for m in msgs(c)[:8]: print(m['date'][:19],m.get('tag'),m.get('_revision_number'),m['message'][:90])
print('tags')
p=pd.read_csv(d/'classified_comments.csv',usecols=['change_number','tag','source','category','decision','patch_set','clean_text'],keep_default_na=False)
e=p[(p.source=='message') & p.change_number.isin(bad.change_number)]
print(e.groupby(['tag','category']).size().sort_values(ascending=False).head(35))
print(e[e.tag.eq('')].clean_text.str[:50].value_counts().head(12))
PY
````

## 588. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
ev=pd.read_csv(out/'event_timeline.csv',low_memory=False)
up=ev[ev.event=='upload']
maps=up.groupby('change_number').patch_set.agg(list).to_dict()
summ=Counter()
for n,ps,start in bad[['change_number',P,'created_utc']].itertuples(index=False,name=None):
 m=msgs(n)
 missing=set(range(1,ps+1))-set(maps.get(n,[]))
 summ[(str(missing),m[0].get('tag'),m[0]['message'][:7],m[0]['date']==start)]+=1
 if not (missing=={1} and m[0].get('tag')=='autogenerated:gerrit:setHashtag'):
    print(n,start,missing,[(e['date'],e.get('tag'),e.get('_revision_number'),e['message'][:80]) for e in m[:2]])
print(summ)
print('missing by project',bad.groupby('project')[[M]].agg(['size','sum']).to_string())
print('upload notices',up.tag.value_counts(dropna=False))
print('match creation other', (up[up.patch_set==1].merge(r,on='change_number').eval('timestamp_utc==created_utc')).sum())
x=up[up.patch_set==1].merge(r,on='change_number')
print((pd.to_datetime(x.timestamp_utc,utc=True,format='mixed')-pd.to_datetime(x.created_utc,utc=True,format='mixed')).value_counts().head())
for status in ['MERGED','ABANDONED']:
 f=r[r.status==status]
 print(status,h.spearman(f,P),h.spearman(f[f[P]>1],P))
 print(h.group_summary(f,G).to_string())
 print('older',sum(f.review_duration_hours>=365*24),sum(f.review_duration_hours>=2*365*24))
PY
````

## 589. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
cs={548966:5,658785:8,738432:4,574679:3,480539:2}
p=pd.read_csv(d/'classified_comments.csv',usecols=['change_number','tag','source','category','decision','patch_set','clean_text','raw_text','record_id'],keep_default_na=False)
for n,ps in cs.items():
 print(n,ps)
 for m in msgs(n):
    if m.get('_revision_number')==ps or str(ps) in m['message'][:22] and ('rebased' in m['message'] or 'patch set' in m['message'][:31].lower()):
        row=p[(p.change_number==n)&(p.record_id==m['id'])].iloc[0]
        print(m['date'][:19],m.get('_revision_number'),row.category,m.get('tag'),m['message'][:120].replace('\n','|'),row.clean_text[:38])
        if m.get('_revision_number')==ps and m['message'].startswith('Patch Set '):break
print('hashtags',sum(msgs(n)[0].get('_revision_number')==1 for n in bad.change_number if n not in cs))
print('stats',sum((bad[P]>1)&~bad.change_number.isin(cs)))
PY
````

## 590. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
for c in [574679,658785,480539,548966,738432]:
 print(c,r.loc[r.change_number==c,[P,M]].values)
 for m in msgs(c):
    if re.search('rebased|published edit|uploaded patch set',m['message'],re.I) or c==574679 and not m.get('tag') and len(m['message'])<180:
        print(m['date'][:19],m.get('_revision_number'),m['message'][:75].replace('\n','|'))
print('misc counts') 
e=pd.read_csv(out/'event_timeline.csv',low_memory=False)
u=e[e.event=='upload']
print(u.text.str.replace(r'\d+','#',regex=True).value_counts().head(25))
print(e[(e.event!='upload') & e.text.fillna('').str.fullmatch(h.LEGACY.pattern+'[. ]*',case=False)][['change_number','event','text']].head(15).to_string(index=False))
print((bad[P]>1).sum())
print((r.review_duration_hours/8760).describe())
PY
````

## 591. Assistant update

````text
The 5+ drop reversed. Those reports averaged 7.47 comments, compared with 2.27 for 3–4 patch sets. I also found 275 histories the sample script couldn’t order. In 270, Gerrit recorded a hashtag event at creation instead of a separate first upload notice. I’ll verify those timestamps and the five older cases against the raw records before reporting timing percentages.
````

## 592. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
p=pd.read_csv(d/'classified_comments.csv',usecols=['change_number','tag','source','category','decision','patch_set','clean_text','raw_text','timestamp_utc'],keep_default_na=False)
ht=p[p.tag=='autogenerated:gerrit:setHashtag'].merge(r[['change_number','created_utc']],on='change_number')
ht=ht[(ht.timestamp_utc==ht.created_utc)&(ht.patch_set==1)]
print(ht.shape,ht.category.value_counts(),sum(ht.change_number.isin(bad.change_number)),ht.patch_set.dtype,ht.patch_set.head())
e=p[(p.source=='message')&(p.tag=='')&p.category.isin(['review','author']) & p.clean_text.str.match(h.LEGACY)]
print(e[['category','change_number','patch_set','clean_text']].head(9).to_string(index=False,max_colwidth=90))
print('ages')
for days in (365,730):
 old=(r.review_duration_hours>=24*days)&(r.status=='ABANDONED')
 for k in (r[old],r[~old],r[~old & (r.status=='ABANDONED')]):
    print(days,len(k),k[P].sum(),k[M].sum(),h.spearman(k,P)[0],h.spearman(k[k[P]>1],P)[0])
    if len(k)<650:print(h.group_summary(k,G).to_string())
t0=allr[(allr[P]>1)&(allr[M]==0)]
print('zero most PS');tbl(t0.nlargest(10,P))
print('rebases');tbl(t0.sort_values('rebase_notices',key=lambda s:pd.to_numeric(s),ascending=False),5)
print('early WIP');tbl(allr[(allr.first_review_timing=='after_final')&(allr[M]>=3)].sort_values('wip_revisions',key=lambda s:pd.to_numeric(s),ascending=False),6)
print('older');tbl(allr[(allr.status=='ABANDONED') & (allr.review_duration_hours>8760)].nlargest(6,P))
print('last rollup');tbl(r.nlargest(5,P))
PY
````

## 593. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))
e=pd.read_csv(out/'event_timeline.csv',low_memory=False); print(e[(e.change_number==574679)&(e.event=='review')][['record_id','patch_set','timestamp_utc','text']].to_string(max_colwidth=70,index=False))
print(r.iloc[:200][['change_number',P,M]].equals(h.load_data(Path('data/analysis/first_200/analysis_dataset.csv'))[['change_number',P,M]]))
print('oldest str',r.loc[r.status=='ABANDONED'].nsmallest(2,'review_duration_hours')[['created_utc','closed_utc']])
print('first hashtag raw',msgs(1014818)[0]['message'][:70])
PY
````

## 594. File edit · completed

````text
update $PROJECT/analyze_h2.py
````

## 595. Command · completed · exit 0

````text
cp data/analysis/all/h2/timing_summary.csv "$TMPDIR/review-h2.kdLmEDUmwa/strict.csv"
.venv/bin/python - <<'PY'
from pathlib import Path
import analyze_h2 as h
d=Path("data/analysis/all")
rep=h.load_data(d/"analysis_dataset.csv")
t,e=h.analyze_history(rep,d/"classified_comments.csv")
print(t.timing_issue.value_counts())
print(e.upload_evidence.value_counts())
print(t.first_review_timing.value_counts())
print(h.timing_summary(t).to_string())
print(t[t.timing_issue.ne("")].head().to_string())
PY
````

## 596. File edit · completed

````text
update $PROJECT/analyze_h2.py
````

## 597. Assistant update

````text
I could order 2,032 of the 2,033 revised reports. One 2018 rebase notice also counts as a review under the frozen classifier, so I kept that report in the correlations and excluded it from timing. Among the ordered reports, 870 received feedback before another upload and 930 had no qualifying feedback at all.
````

## 598. Command · completed · exit 0

````text
set -e
.venv/bin/python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv --by-status --output-dir "data/analysis/all/h2"
for f in "data/analysis/all/h2"/*.png; do sips -Z 950 "$f" --out "$TMPDIR/review-h2.kdLmEDUmwa/$(basename "$f")" >/dev/null; done
````

## 599. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
print(pd.read_csv(out/'status_timing.csv').iloc[:14,:-1].to_string(index=False))
f=allr[allr.first_review_timing=='no_feedback']
print("Zero",len(f),(f[P]-1).sum())
signals=f[['wip_revisions','rebase_notices','commit_message_updates']].astype('int')
print((signals>0).sum(),(signals.sum(axis=1)>0).sum(),signals.sum())
print("multi", pd.crosstab(allr[G],allr.first_review_timing).to_string())
print('late',pd.to_numeric(t.reviews_targeting_older_patch_sets).sum())
print('revision distribution',pd.to_numeric(t.revisions_with_new_feedback).fillna(-1).value_counts().sort_index().to_dict())
print('multi overlaps',pd.crosstab(allr[G],allr[M]>0))
print('raw events',ev.groupby(['event','source']).size())
print('long tail', r.nlargest(10,M)[[P,M]].to_numpy().T)
print('early vs late counts',ev[ev.event=='review'].groupby('latest_patch_set_when_posted').size().nlargest(7))
print('ongoing')
for pattern,ids in [(r'fix(ed|ing)? (a |the )?(CI|zuul|gate|failing)|to (fix|get) (the )?(ci|zuul|gate)|CI failure|address(es|ed)? .*failure',set(f.change_number)),(r'per .*suggestion|your suggestion|as (you )?(suggested|requested)|as per (the )?review|based on your',set(allr[(allr[P].between(4,10))&(allr[M].between(3,13))&~allr.change_number.isin(r.head(200).change_number)].change_number))]:
 sel=ev[ev.change_number.isin(ids)&(ev.event=='author')&ev.text.str.contains(pattern,case=False)]
 print(sel[['change_number','patch_set','text']].head(15).to_string(index=False,max_colwidth=98))
show(1008847,lim=200)
PY
````

## 600. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/patch_set_scatter.png
````

## 601. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/patch_set_boxplot.png
````

## 602. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/first_feedback.png
````

## 603. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/status_comparison.png
````

## 604. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
show(1015593,1016884,1011263,1016051,lim=245)
for n in [1012810,910511,893240,1014027,1004042,983750,1017051,1012785,548966,952980,1016051,1008847]:
 k=allr.set_index("change_number").loc[n]
 a=msgs(n)
 print(n,k.project,k.status,'PS',k[P], 'comments',k[M],k['uncertain_count'],'WIP,reb,commit:',tuple(k[['wip_revisions','rebase_notices','commit_message_updates']]),'failed/passed ps:', [m.get('_revision_number') for m in a if 'Build failed (check pipeline)' in m['message']][:16], [m.get('_revision_number') for m in a if 'Build succeeded (check pipeline)' in m['message']][:10], 'final',k.final_upload_utc[:16], 'closed',k.closed_utc[:16])
 print([(m['date'][:16],m['message'][:124]) for m in a if 'Abandoned' in m['message'] or 'Ready for review' in m['message']][:3])
PY
````

## 605. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
z=ev[(ev.event=='author')&ev.change_number.isin(r.loc[(r[P]>=3)&(r[M]<=4),'change_number']) & ev.text.str.contains(r'\bCI\b|failing|zuul|tests failed|pipeline|build fail|fix.*job|rerun|recheck|test failure',case=False,regex=True)]
print(z[['change_number','patch_set','text']].head(27).to_string(index=False,max_colwidth=130))
show(952980,lim=300,filtertext='^(?!Uploaded|Patch Set|Commit message|Published edit)')
for n in [1004042,983750,548966,1016051,952980,1012810,910511]:
 print(n)
 a=msgs(n)
 ca=Counter([(m.get('tag','-'),m['author'].get('name','-')) for m in a if 'Build failed (check pipeline)' in m['message']])
 print(ca)
 print('notes:',[(m['date'][:16],m.get('_revision_number'),m['message'][:64]) for m in a if not m.get('tag') and 'Build' not in m['message'] and 'ploaded patch' not in m['message'] and 'Published edit' not in m['message'] and 'was rebased' not in m['message']][:6])
 for m in [m for m in a if 'Build failed (check pipeline)' in m['message']][:1]:
    print('failed:',m['date'][:16],m.get('_revision_number'),[line[:90] for line in m['message'].splitlines() if 'FAILURE' in line][:2])
PY
````

## 606. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
show(1012786,1003081,lim=450)
sel=ev[(ev.event=='review') & ev.text.str.contains(r'new patch ?set|latest (?:version|patch ?set)|in (?:the )?(?:previous|latest) (?:version|ps|patch)|you (?:have )?(?:added|removed|changed)|introduced (?:in|by) (?:PS|patch set)',case=False)&ev.change_number.isin(r.iloc[200:][r.iloc[200:][M]<=14].change_number)]
print(sel[['change_number','patch_set','text']].head(20).to_string(index=False,max_colwidth=114))
print('PS related')
for n in [1016051,1012786,1003081,983750]:
 for m in msgs(n):
    t1=m['message'];mt=re.search(r'Build (succeeded|failed) \(check pipeline\)',t1)
    if mt:print(n,m.get('_revision_number'),m['date'][:16],mt[1],','.join([line.split()[1] for line in t1.splitlines() if 'FAILURE' in line and line.startswith('- ')])[:90])
print('rebase IDs', ev[(ev.change_number==1004042)&~ev.text.str.contains('rebased')][['timestamp_utc','event','text']].to_string(index=False,max_colwidth=110))
PY
````

## 607. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
show(1012735,1010212,lim=260)
for idx in [23842,23845,3112,3113,3117,3118,3130,1549,1552,7575,7063,13389,13462,19141]:
 row=ev.loc[idx];print(idx,row.record_id, row.timestamp_utc, row.source, row.text[:1100].replace('\n',' ') if idx in [23842,23845,1549,1552] else '')
print('summary')
print(r[r[P]>=5][M].quantile([.1,.25,.5,.75,.90,.95,.99]))
for n in [952980,910511,1012786,1003081,1008847,1011263,1004042,1015593,1016051,548966]:
 q=allr[allr.change_number==n].iloc[0]
 print(n,q[G],q.url, q.revisions_with_new_feedback,q.revisions_with_earlier_feedback_only,q.revisions_without_prior_feedback,'uncertain=',q.uncertain_count)
print('strict')
print(pd.read_csv(tmp/'strict.csv').iloc[:,1:].to_string(index=False))
print('of never',2421/7786,2061/7786,'sample', (4378-984)/(586-10))
PY
````

## 608. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
for n in [1011263,1015593,1008847,1012786,1003081,1004042,952980,910511,548966]:
 f=ev[ev.change_number==n]
 print(n,'reviews older',allr.set_index('change_number').loc[n,'reviews_targeting_older_patch_sets'])
 print([(i.timestamp_utc[:19],i.record_id,i.patch_set) for i in f[f.event=='upload'].itertuples()][:4 if n!=1011263 else 5])
a=pd.read_csv(d/'classified_comments.csv',usecols=['change_number','category','decision','timestamp_utc','reason','raw_text'])
print(a[(a.change_number==952980)&a.decision.eq('uncertain')][['category','timestamp_utc','reason','raw_text']].to_string(index=False,max_colwidth=65))
print("preclose snapshot")
print(allr[(allr.first_review_timing=='after_final')&(allr.data_quality_flags=='review_outside_lifetime')][['change_number','first_review_utc','closed_utc']].to_string(index=False))
print((allr[P]-1).sum(), round(4378/7550*100,3))
print('extra',[(f,round(f*100,2)) for f in [870/2032,870/1102,691/1102,353/870,589/7544,386/585,784/2032,930/2032,1621/2032,4482/7786,3304/7786,984/4378]])
print('no multiple earliest etc')
print(ev[(ev.event=='review')&(~ev.change_number.isin(bad.change_number))].groupby('latest_patch_set_when_posted').size().sum())
PY
````

## 609. File edit · completed

````text
update $PROJECT/analyze_h2.py
````

## 610. File edit · completed

````text
update $PROJECT/analyze_h2.py
````

## 611. Assistant update

````text
The relationship holds separately for merged reports (ρ = 0.464) and abandoned reports (ρ = 0.360). Removing abandoned reports that were open for at least a year leaves the overall correlation at 0.448. I also found author replies that explicitly connect uploads to reviewer requests, failed tests and rebases, which give stronger evidence about motivation than timing alone.
````

## 612. Command · completed · exit 0

````text
set -e
.venv/bin/python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv --by-status --output-dir "data/analysis/all/h2"
for f in "data/analysis/all/h2"/*.png; do sips -Z 950 "$f" --out "$TMPDIR/review-h2.kdLmEDUmwa/$(basename "$f")" >/dev/null; done
````

## 613. File edit · completed

````text
update $PROJECT/test_analyze_h2.py
````

## 614. Command · completed · exit 0

````text
.venv/bin/python -m unittest test_analyze_h2 -q; cat data/analysis/all/h2/revision_feedback.csv; git diff --check; git status --short
````

## 615. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/first_feedback.png
````

## 616. Image inspected

````text
file://$TMPDIR/review-h2.kdLmEDUmwa/revision_feedback.png
````

## 617. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
joined=allr.set_index("change_number")
counts=Counter();errors=Counter()
evgroup={n:g for n,g in ev.groupby('change_number')}
for n,row in joined.iterrows():
 data=raw(n)
 assert data['detail']['_number']==n
 mapping={m['id']:m for m in data['detail']['messages']}
 psmap={c['id']:c for group in data['comments'].values() for c in group}
 allposts=evgroup[n]
 assert not allposts.duplicated(['source','record_id']).any()
 times=[]
 reviews=[]
 for e in allposts.itertuples():
    post=(mapping if e.source=='message' else psmap)[e.record_id]
    when=pd.Timestamp(e.timestamp_utc)
    assert when==h.utc(post['date' if e.source=='message' else 'updated'])
    counts[(e.event,e.source)]+=1
    if e.event=='review':
        reviews.append(when)
        if e.source=='comment':
            ref=post.get('change_message_id')
            if ref in mapping and when==h.utc(mapping[ref]['date']):counts['paired posts']+=1
            else:errors['unmatched parent']+=1
    if e.event=='upload' or e.upload_evidence:
        assert post.get('_revision_number')==len(times)+1
        assert e.patch_set==len(times)+1
        if e.upload_evidence=='ps1_hashtag_at_creation':
            assert post.get('tag')==h.HASHTAG
        elif e.upload_evidence:
            assert 'was rebased' in post['message'] or 'Published edit on patch set' in post['message']
        times.append(when)
 assert len(times)==row[P] and len(reviews)==row[M] and times==sorted(times) and times[0]==h.utc(data['detail']['created'])
 if row.timing_issue:
    assert set(times)&set(reviews)
    print('tie',n)
    continue
 assert not(set(times)&set(reviews))
 if len(times)>1:
    counts['multi']+=1
    index=np.searchsorted(times,reviews[0]) if reviews else None
    expected='no_feedback' if index is None else 'before_second' if index==1 else 'after_final' if index==len(times) else 'between_second_and_final'
    assert expected==row.first_review_timing
    counts[expected]+=1
    for a,b in zip(times,times[1:]):
        if any(a<v<b for v in reviews): counts['fresh']+=1
        elif any(v<a for v in reviews): counts['earlier']+=1
        else: counts['later' if reviews else 'never']+=1
print(counts,errors)
print('strict timing')
print(pd.crosstab(allr.first_review_timing,~allr.change_number.isin(ev[ev.upload_evidence!=''].change_number)).to_string())
print('370d',pd.read_csv(out/'status_correlations.csv').iloc[:,:-1].to_string(index=False))
print('5+ pct and rates')
print(386/585,386/412,870/1102, 2421/7786, 1-1649/7786, (4378-984)/(586-10))
print("group-by timing earliest")
print((t[t.first_review_timing.isin(['before_second','between_second_and_final'])].revisions_with_new_feedback.astype('int')>=2).sum())
PY
````

## 618. Command · completed · exit 0

````text
git diff --stat; cat data/analysis/all/h2/timing_summary.csv; ls -lh data/analysis/all/h2
````

## 619. Command · completed · exit 0

````text
set -e
dest="$TMPDIR/review-h2.kdLmEDUmwa"
.venv/bin/python analyze_h2.py --csv data/analysis/first_200/analysis_dataset.csv --output-dir "$dest/sample" > "$dest/sample.log"
for file in "$dest"/sample/*.csv; do cmp "$file" "data/analysis/first_200/h2/$(basename "$file")"; done
echo "All five sample CSVs match."
.venv/bin/python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv --output-dir "$dest/final" --by-status > "$dest/final.log"
for file in "$dest"/final/*; do cmp "$file" "data/analysis/all/h2/$(basename "$file")"; done
echo "Full regeneration matches."

````

## 620. Assistant update

````text
I verified the upload and review timestamps against the raw JSON. The revised script reproduced all five original sample CSVs exactly, and a second full run reproduced every new CSV and figure. I’m writing up the cases and separating two questions in the report — whether a revision followed any earlier feedback and whether it followed a new comment since the previous upload.
````

## 621. File edit · completed

````text
add $PROJECT/data/analysis/all/h2/findings.md
````

## 622. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
from PIL import Image
doc=(out/'findings.md').read_text()
urls=re.findall(r'\]\(([^)]+)\)',doc)
cases=set()
for u in urls:
 if u.startswith('https://'):
    p,n,post=re.match(r'^https://review\.opendev\.org/c/([^+]+)/\+/(\d+)(?:/comment/([^/]+)/)?$',u).groups()
    dat=raw(n)
    if dat['detail']['project']!=p:print('bad',n,dat['detail']['project'])
    if post:assert post in [c['id'] for lst in dat['comments'].values() for c in lst],u
    cases.add(int(n))
 else:assert (out/u).is_file(),u
print(len(urls),len(cases))
tbl(r[r.change_number.isin(cases)],12)
for p in out.glob('*.png'):
 with Image.open(p) as im:
    print(p.name,im.size,im.info['dpi'])
    im.verify()
print("percent",575/930,89/296)
print(len(list(out.glob("*.csv"))))
for row in pd.read_csv(out/'status_correlations.csv').itertuples():
 x=r[~r.status.eq('ABANDONED')] if row.scope=='merged' else r.copy()
 if row.scope.startswith('abandoned'): x=x[x.status.eq('ABANDONED')]
 if '365d' in row.scope or '730d' in row.scope:
    limit=365 if '365d' in row.scope else 730
    x=x[(x.status=='MERGED') | (x.review_duration_hours<limit*24)]
 assert len(x)==row.reports
 assert abs(x[P].rank().corr(x[M].rank())-row.spearman_rho)<1e-9
 m=x[x[P]>1]
 assert len(m)==row.multi_reports and abs(m[P].rank().corr(m[M].rank())-row.multi_spearman_rho)<1e-9
print('status checks ok')
print((r.review_duration_hours>=24*365).sum())
print('first review late',sum(pd.to_datetime(allr[allr.first_review_timing=='after_final'].first_review_utc,utc=True)>pd.to_datetime(allr[allr.first_review_timing=='after_final'].closed_utc,utc=True)))
print('1011263 review',ev.loc[[3112,3113,3117,3118,3120],['timestamp_utc','text']].to_string(max_colwidth=87))
print('952980',[(c['patch_set'],c['updated'],c['message'][:55]) for v in raw(952980)['comments'].values() for c in v if c['message'].strip()=='Done'])
PY
````

## 623. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import json, csv, re, collections
from collections import Counter,defaultdict
import pandas as pd,numpy as np
import analyze_h2 as h
out=Path("data/analysis/all/h2")
d=out.parent
tmp=Path('$TMPDIR/review-h2.kdLmEDUmwa')
P=h.PATCHES; M=h.METRIC; G=h.GROUP
r=h.load_data(d/'analysis_dataset.csv')
t=pd.read_csv(out/'report_timing.csv',keep_default_na=False)
allr=r.merge(t.drop(columns=['dataset']),on=['change_number',P,M],validate='1:1')
bad=allr[allr.timing_issue.ne('')]
def raw(n):
 return json.loads(Path(f'data/{n}.json').read_text())
def msgs(n):return raw(n)['detail']['messages']
def tbl(k,n=10):
 print(k[['change_number','project','status','created_utc',P,M,'subject']].rename(columns={P:'PS',M:'reviews'}).assign(subject=k.subject.str[:58],created_utc=k.created_utc.str[:10]).head(n).to_string(index=False))

ev=pd.read_csv(out/'event_timeline.csv',low_memory=False,keep_default_na=False)
def show(*ids,lim=180,filtertext=None,tail=0):
 for n in ids:
    q=allr.set_index('change_number').loc[n]
    print(n,q.project,q.subject,q.status,q[P],q[M],'closed',q.closed_utc[:16],q.first_review_timing)
    f=ev[ev.change_number==n]
    for row in f.iloc[tail:].itertuples():
        value=' '.join(row.text.split())
        if filtertext and not re.search(filtertext,value,re.I): continue
        print(row.Index,row.timestamp_utc[:16],int(row.patch_set or 0),row.event, value[:lim])
print(ev.loc[13398:13404,['change_number','timestamp_utc','event','patch_set','text']].to_string(index=False,max_colwidth=100))
print('comp 5+ rates',r[(r[P]>=5)&(r.status=='ABANDONED')].shape)
print('by ps',[(n,len(msgs(n))) for n in [1004042,548966]])
print('system tx',[(e['date'],e['message'][:110]) for e in msgs(952980) if e.get('_revision_number') in [1,13] and not e.get('tag')])
PY
````

## 624. Command · completed · exit 0

````text
find data/analysis data/validation -type f ! -path 'data/analysis/all/h2/*' -exec shasum -a 256 {} + | sort
````

## 625. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
f=Path('data/analysis/all/h2/findings.md')
doc=f.read_text()
assert 'The author replied on patch set 13.' in doc
f.write_text(doc.replace('The author replied on patch set 13.', 'The author replied to the original thread while patch set 13 was current.'))
PY
git diff --check; git status --short; .venv/bin/python -m unittest test_analyze_h2 -q
````

## 626. Command · completed · exit 0

````text
pwd; git status --short; git log -2 --oneline; ls -lh data/analysis/all/h2/; grep -n 'resolve_uploads\|by-status' analyze_h2.py; ls -ld results README.md; git diff --stat
````

## 627. Command · completed · exit 0

````text
ls -l results/h2; grep -n 'H2\|analysis/all' README.md | head; grep -n -o 'The author replied [^.]*' results/h2/findings.md 2>/dev/null || true
````

## 628. Assistant reply

````text
## H2 — Full dataset results

**The relationship is stronger than in our initial sample, and the drop in average comments for reports with 5+ patch sets has disappeared.**

### 1. Spearman’s correlation

| Dataset | All reports | 2+ patch sets |
|---|---:|---:|
| Initial 200 reports | 0.403 | 0.229 |
| **Full dataset** | **0.448** | **0.352** |
| Merged reports | 0.464 | 0.368 |
| Abandoned reports | 0.360 | 0.268 |

The overall correlation has a two-sided permutation **p-value of 0.00001**, using the original methodology.

H2 shows a stronger association than H1, where we obtained ρ = 0.234.

### 2. Comparison by patch set count

| Patch sets | Reports | Mean | Median | Received feedback | Sample mean |
|---|---:|---:|---:|---:|---:|
| 1 | 2,169 | 0.35 | 0 | 21.4% | 0.22 |
| 2 | 779 | 1.16 | 0 | 41.7% | 0.79 |
| 3–4 | 668 | 2.27 | 1 | 54.6% | 1.79 |
| 5+ | 586 | **7.47** | **3** | **70.5%** | 1.17 |

The original sample contained just 12 reports with five or more patch sets. We now have 586.

Interestingly, all ten of the most discussed reports belong to this group. Together, they account for 22.5% of its comments. The increase in median and feedback percentage also shows that the pattern extends beyond those extreme cases.

![Review comments by patch set count](./data/analysis/all/h2/patch_set_boxplot.png)

### 3. Reverse causality — Which came first?

There were 2,033 reports with multiple patch sets. I could establish an unambiguous timeline for 2,032.

| First qualifying feedback | Reports | Percentage |
|---|---:|---:|
| Before patch set 2 | 411 | 20.2% |
| After patch set 2, before final upload | 459 | 22.6% |
| After final upload | 232 | 11.4% |
| No feedback throughout history | 930 | 45.8% |

Two particularly important findings emerged.

- **78.9%** of revised reports that received feedback had at least one subsequent upload.
- **79.8%** of all revised reports reached patch set 2 before receiving any qualifying feedback.

These findings are compatible. Contributors frequently revise changes independently before reviewers become involved.

#### Looking at individual revisions

Across 7,786 revisions with clear timing:

| Feedback preceding the revision | Revisions | Percentage |
|---|---:|---:|
| New feedback since previous upload | 1,649 | 21.2% |
| Earlier feedback only | 1,655 | 21.3% |
| First feedback came later | 2,061 | 26.5% |
| No feedback throughout history | 2,421 | 31.1% |

**57.6% of all revisions happened without any preceding qualifying feedback.**

![Feedback preceding individual revisions](./data/analysis/all/h2/revision_feedback.png)

Among the 930 revised reports without feedback, 358 had rebase notices, 237 had commit-message updates and 125 had work-in-progress revisions. These categories overlap.

### 4. Are older abandoned reports influencing the results?

I ran two exploratory sensitivity checks using elapsed time between creation and closure.

| Exclusion | Remaining reports | Overall ρ | Abandoned ρ |
|---|---:|---:|---:|
| None | 4,202 | 0.448 | 0.360 |
| Abandoned after 365+ days | 4,097 | 0.448 | 0.332 |
| Abandoned after 730+ days | 4,141 | 0.449 | 0.349 |

Older abandoned reports have very little influence on the overall correlation.

However, merged reports show a stronger relationship, particularly in the 5+ group, where they average 8.01 comments compared with 4.90 for abandoned reports.

![Merged and abandoned report comparison](./data/analysis/all/h2/status_comparison.png)

### 5. Actual case studies

#### Reviewer feedback prompted revisions

**[1015593 — OpenStack SDK](https://review.opendev.org/c/openstack/openstacksdk/+/1015593) · 5 patch sets, 5 comments**

On November 25, a reviewer suggested tracking configuration ownership to prevent closing a shared session.

- **15:03 UTC** — Reviewer proposed the solution.
- **17:14:14 UTC** — Author uploaded patch set 3.
- **17:14:46 UTC** — Author explicitly confirmed implementing the suggestion and adding a regression test.

This provides particularly strong evidence of feedback motivating a revision.

#### Revisions generated further feedback

**[1011263 — Tempest](https://review.opendev.org/c/openstack/tempest/+/1011263) · 8 patch sets, 8 comments**

A reviewer recommended removing a redundant assertion. The author made the change in patch set 3.

Another reviewer subsequently noticed that the commit message still described the removed assertion and questioned an existing skipped test.

The resulting discussion prompted further changes. This is a good example of both directions operating within the same report.

#### CI failures drove revisions

**[1012786 — StarlingX monitoring](https://review.opendev.org/c/starlingx/monitoring/+/1012786) · 4 patch sets, 1 comment**

Checks failed on patch sets 1 and 3 and passed on 2 and 4. The author explicitly explained that both corrective revisions addressed a hanging Python test caused by a mocked clock that never advanced.

#### Rebases inflated revision counts

**[1004042 — StarlingX shared build cache](https://review.opendev.org/c/starlingx/root/+/1004042) · 20 patch sets, 0 comments**

Gerrit identified **18 of the 19 revisions as rebases**.

#### An extreme abandoned report

**[952980 — Kayobe Redfish testing](https://review.opendev.org/c/openstack/kayobe/+/952980) · 72 patch sets, 2 comments**

All 71 revisions carried work-in-progress tags. The final upload occurred in November 2025, a year before abandonment.

The first reviewer comment preceded patch set 2 by only 26 seconds. The second arrived months after the final upload, asking whether newer tooling had made the change redundant.

Attributing all 71 revisions to reviewer feedback would be highly misleading.

### 6. Saved results

All five figures are saved at 300 DPI.

- [Scatter plot](./data/analysis/all/h2/patch_set_scatter.png)
- [Box plot](./data/analysis/all/h2/patch_set_boxplot.png)
- [First feedback timeline](./data/analysis/all/h2/first_feedback.png)
- [Individual revision timeline](./data/analysis/all/h2/revision_feedback.png)
- [Merged versus abandoned comparison](./data/analysis/all/h2/status_comparison.png)
- [Complete findings and detailed case studies](./data/analysis/all/h2/findings.md)
- [Report-level timing CSV](./data/analysis/all/h2/report_timing.csv)
- [Complete event timeline CSV](./data/analysis/all/h2/event_timeline.csv)

### Conclusion

**H2 is supported as an association.** Reports with more patch sets tend to receive more review comments, consistently across both closure statuses.

The reverse causality evidence is particularly important for the final report. Reviewer feedback can prompt revisions, revisions can create new discussion, and many revisions arise independently through CI troubleshooting, rebasing and ongoing development.

I also improved recognition of 274 previously incomplete upload histories without changing the frozen classifier. One remaining ambiguous report was excluded from timing calculations only.

All 11 H2 tests pass. The original sample results remain unchanged, and H3 has been left untouched.
````

## 629. Prompt

````text
Once H2 is finished and the findings are saved lets move on to H3 using all 4202 reports. Run the existing H3 analysis on the full dataset, keep the same definition of the first completed Zuul check on patch set 1 and compare only feedback posted afterwards. Keep missing results separate.

Compare the results with the first 200. Check how many comments were posted after a later successful build and how often a rerun passed on the same patch set. Read a few real discussions from both groups and find cases where people discussed the failure itself and cases where they were talking about something else. Don't infer the cause of a failure just from a rerun.

Save the final figures, stats and concise findings with links under data/analysis/all/h3. Check the results, keep prior samples and the classifier intact, and leave Git to me.
````

## 630. Assistant update

````text
I’ll check the saved H2 findings and the original H3 definitions, then run H3 on all 4,202 reports. I’ll verify the timing against the raw histories and look for discussions that explain what reviewers were responding to. I’ll leave Git alone.
````

## 631. Command · completed · exit 0

````text
pwd; ls -l data/analysis/all/; ls -l data/analysis/all/h2/findings.md; ls -l data/analysis/first_200/h3; cat analyze_h3.py; cat data/analysis/first_200/h3/findings.md; cat data/analysis/first_200/h3/*.csv | head -10
````

## 632. Command · completed · exit 0

````text
(find data/analysis data/validation -type f ! -path 'data/analysis/all/h3/*' -exec shasum -a 256 {} +; shasum -a 256 classify_comments.py analyze_h3.py prepare_dataset.py) | sort
````

## 633. Command · completed · exit 0

````text
mktemp -d -t gerrit-h3
````

## 634. Command · completed · exit 0

````text
set -e
tail -56 analyze_h3.py; sed -n '20,72p' prepare_dataset.py; cat data/analysis/first_200/h3/mann_whitney.csv; shasum -a 256 classify_comments.py; (cd data/analysis/all && shasum -a 256 -c checksums.sha256 | grep -v audit)
.venv/bin/python analyze_h3.py --csv data/analysis/all/analysis_dataset.csv --output-dir data/analysis/all/h3
````

## 635. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
print(pd.read_csv(out/'mann_whitney.csv').to_string(index=False))
print(r.initial_ci_missing_reason.value_counts())
print('first comparable',r.head(200).equals(r0),r.iloc[:200][['change_number',CI,POST,TIME,M]].equals(r0[['change_number',CI,POST,TIME,M]]))
for h in a0,a:
 for g,k in h.groupby(CI):
    t=k.first_later_pass_utc.notna()
    ct=k[POST]
    after=k.reviews_after_later_pass
    print(len(h),g, 'n',len(k),'later pass',sum(t),'ps1 any',k.later_pass_on_ps1.sum(),'ps1 first',k.first_later_pass_patch_set.eq(1).sum(),'PS1 reran',k.ps1_check_result_count.gt(1).sum(),'cnt',ct.sum(),'after later',after.sum(),'ties',k.reviews_tied_with_later_pass.sum(),'before later',(ct-after)[t].sum(),'never',ct[~t].sum(), 'after/ps1',after[k.first_later_pass_patch_set==1].sum(),'after/other',after[k.first_later_pass_patch_set>1].sum())
    print('reports', 'feedback after',sum(after>0),'only_after',sum((after==ct)&(ct>0)),'before',sum((ct>after)&t),'no_pass_wcomments',sum((ct>0)&~t),'pass & fdbk',sum(t&(ct>0)))
    print('mean med',ct.mean(),ct.quantile([.25,.5,.75]).tolist(),'abandoned',k.status.eq('ABANDONED').sum(),'initial issues nonvote',k.initial_nonvoting_issues.notna().sum(),'hours',((pd.to_datetime(k.closed_utc,utc=True)-pd.to_datetime(k[TIME],utc=True,format="mixed")).dt.total_seconds()/3600).median())
print('counts', r.groupby(CI)[M].sum(),v.groupby([CI,'source']).size())
print(a.nlargest(8,POST)[['change_number',CI,'project',POST,'reviews_after_later_pass','first_later_pass_patch_set']].to_string(index=False))
print('candidates for case studies')
k=v.merge(a[['change_number','project','initial_job_issues','initial_nonvoting_issues','first_later_pass_utc',POST,'later_pass_on_ps1']],on='change_number')
for g,sub in k[~k.change_number.isin(ids0) & (k[POST]<12) & k.text.str.contains(r'\bCI\b|zuul|build fail|test fail|failed job|failing|FAILURE|non.voting|retry.limit',case=False,na=False)].groupby(CI):
 print(g,len(sub))
 print(sub[(~sub.after_later_pass)].drop_duplicates(subset='change_number')[['change_number','project',POST,'text']].head(24).to_string(index=False,max_colwidth=100))
PY
````

## 636. Command · completed · exit 0

````text
set -e
.venv/bin/python -m unittest test_analyze_h3 -q
cat data/analysis/all/h3/mann_whitney.csv
for f in data/analysis/all/h3/*.png; do sips -Z 1024 "$f" --out "$TMPDIR/gerrit-h3.mvbrW7rvMU/$(basename "$f")" >/dev/null; done
````

## 637. Image inspected

````text
file://$TMPDIR/gerrit-h3.mvbrW7rvMU/post_ci_boxplot.png
````

## 638. Image inspected

````text
file://$TMPDIR/gerrit-h3.mvbrW7rvMU/feedback_rates.png
````

## 639. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
case(1012318,1015711,1013489,1010162,1013609,1015593,limit=215)
print('other failures passing on rerun')
sel=a[(a[CI]=='FAILED')&a.later_pass_on_ps1&~a.change_number.isin(ids0)&a[POST].between(2,5)]
print(sel[['change_number','project','subject','initial_job_issues',POST]].head(15).to_string(index=False,max_colwidth=55))
PY
````

## 640. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
case(1010162,1013609,1014218,1015711,1015028,limit=340)
print('other passed nova')
print(a[(a[CI]=='PASSED') & (a.project=='openstack/nova') & (~a.change_number.isin(ids0)) & a[POST].between(2,6)][['change_number','subject',POST]].head(10).to_string(index=False))
for n in (1014218,1015711):
 data=raw(n)
 owner=data['detail']['owner']['_account_id']
 for p in [p for l in data['comments'].values() for p in l]:
    if p['author']['_account_id']==owner:
        print(n,p['id'],p['updated'],p['message'][:530])
PY
````

## 641. Assistant update

````text
The full run found a small difference. After the first check, 41.7% of initially failing reports received feedback, compared with 36.6% of passing reports. I’ll verify the rerun counts from the raw JSON and distinguish reports that ever passed on patch set 1 from those that passed on the very next completed check.
````

## 642. Command · failed · exit 1

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
case(1004890,1017695,1012432,limit=370)
for n in [1014218,1012318,1010162]:
 doc=raw(n)
 print(n,doc['detail']['owner'].get('name'),doc['detail']['status'])
 for m in doc['detail']['messages']:
    if n==1014218 and 'cloning' in m['message']: print(m['author'].get('name'),m['message'][:700],m['id'])
 for x in sum(doc['comments'].values(),[]):
    if x.get('id') in ['eee4e94c_c716d5dc','c0bfa890_c888bb87','5bdea359_3b42148f','68fe5660_f9a34f58']:print(x.get('id'),x['message'][:520])
print('sample mismatch', [c for c in r.columns if not r.head(200)[c].equals(r0[c])])
print('.post sample identical',set(zip(v0.change_number,v0.record_id))==set((z.change_number,z.record_id) for z in v.itertuples() if z.change_number in ids0))
PY
````

## 643. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
print('sample mismatch', [c for c in r.columns.intersection(r0.columns) if not r.head(200)[c].equals(r0[c])])
print('post sample identical',set(zip(v0.change_number,v0.record_id))==set((z.change_number,z.record_id) for z in v.itertuples() if z.change_number in ids0))
case(1007428,1007429,1015712,limit=280)
u=a[(a.project=='starlingx/config')&(a[CI]=='PASSED')&(~a.change_number.isin(ids0))&a[POST].between(2,5)]
print(u[['change_number','subject',POST]].head(7).to_string(index=False))
print('abs',sum((r[CI]!='MISSING') & (r[POST]==0)))
print('ps1 rerun flags',a.groupby(CI).ps1_check_result_count.value_counts().to_dict())
PY
````

## 644. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
case(1014217,1014219,limit=420)
for n in (1014217,1014218,1014219):
 data=raw(n)
 print(n,data['detail']['owner']['name'],data['detail'].get('topic'),data['detail']['subject'])
 for m in data['detail']['messages']:
    if 'sysinv-tox-bandit failure' in m['message'] or 'UDS' in m['message'] or 'derive_uds_path' in m['message']:print(m['date'],m['message'][:590])
 for p in [p for l in data['comments'].values() for p in l]:
    if p['author']['_account_id']==data['detail']['owner']['_account_id']:
        print(n,p['id'],p['updated'],p['message'][:240])
PY
````

## 645. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
# Verify primary output directly against local JSON event IDs and timestamps.
import bisect,math
pat=re.compile(r"^Build (succeeded|failed) \(check pipeline\)(?=[.\s]|$)",re.I|re.M)
reviews=defaultdict(dict)
csv.field_size_limit(32*1024*1024)
with (d/'classified_comments.csv').open() as fp:
 for row in csv.DictReader(fp):
    if row['decision']!='included':continue
    ident=(row['source'],row['record_id'])
    block=reviews[int(row['change_number'])]
    assert ident not in block
    block[ident]=(row['timestamp_utc'],row['clean_text'])
hist=a.set_index('change_number',verify_integrity=True)
post={(z.change_number,z.source,z.record_id):z for z in v.itertuples()}
assert len(post)==len(v) and len(r)==r.change_number.nunique()==4202
missing=pd.read_csv(out/'missing_ci.csv')
assert missing.change_number.is_unique and set(missing.change_number)==set(r.loc[r[CI]=='MISSING','change_number'])
assert missing[[TIME,POST,'initial_ci_message_id']].isna().all().all()
assert set(hist.index)==set(r.change_number)-set(missing.change_number)
assert set(zip(v0.change_number,v0.record_id))==set((z.change_number,z.record_id) for z in v.itertuples() if z.change_number in ids0)
assert r.head(200)[['change_number',CI,TIME,'initial_ci_message_id',M,POST]].equals(r0[['change_number',CI,TIME,'initial_ci_message_id',M,POST]])
totals=Counter();reruns=[];rows=[]
for z in r.itertuples():
 n=z.change_number
 doc=raw(n);messages=doc['detail']['messages']
 assert doc['detail']['_number']==n
 times={('message',p['id']):p['date'] for p in messages}
 times.update({('comment',p['id']):p['updated'] for lst in doc['comments'].values() for p in lst})
 assert len(reviews[n])==z.review_comment_count
 for ident,(ts,_) in reviews[n].items():assert ts==times[ident]
 tagged=[m for m in messages if (m.get('author') or {}).get('_account_id')==22348 and m.get('tag')=='autogenerated:zuul:check']
 builds=[]
 for m in tagged:
    match=pat.search(m['message'])
    if match:builds.append((m['date'],m.get('_revision_number'),'PASSED' if match[1].lower()=='succeeded' else 'FAILED',m['id']))
 builds.sort()
 ps1=[b for b in builds if b[1]==1]
 assert len(ps1)==z.ps1_check_result_count
 if not ps1:
    why='no_completed_ps1_build' if any(m.get('_revision_number')==1 for m in tagged) else 'later_patch_sets_only' if any((m.get('_revision_number') or 0)>1 for m in tagged) else 'no_zuul_check'
    assert z.initial_ci_result=='MISSING' and z.initial_ci_missing_reason==why
    totals[why]+=1
    continue
 start,_,initial,key=ps1[0]
 assert (start,initial,key)==(z.initial_ci_timestamp_utc,z.initial_ci_result,z.initial_ci_message_id)
 assert len({e[0] for e in ps1})==len(ps1)
 h=hist.loc[n]
 assert (key,initial)==(h.initial_ci_message_id,h.initial_ci_result)
 assert pd.Timestamp(h.initial_ci_timestamp_utc)==pd.Timestamp(start,tz='UTC')
 later=[b for b in builds if b[0]>start and b[2]=='PASSED']
 when=later[0][0] if later else None
 if later:
    assert pd.Timestamp(h.first_later_pass_utc)==pd.Timestamp(when,tz='UTC')
    assert h.first_later_pass_patch_set==later[0][1]
 else:assert pd.isna(h.first_later_pass_utc)
 runs=ps1[1:]
 for k,(at,ps,result,ref) in enumerate(runs,1):
    reruns.append(dict(change_number=n,initial_ci_result=initial,initial_ci_timestamp_utc=start,rerun_number=k,rerun_utc=at,rerun_result=result,zuul_message_id=ref,url=z.url))
 wins=sum(b[2]=='PASSED' for b in runs)
 assert h.later_pass_on_ps1==bool(wins)
 counts=Counter()
 for (source,record),(ts,body) in reviews[n].items():
    if ts<=start:
        totals['pre']+=1;totals['ties']+=int(ts==start)
        assert (n,source,record) not in post
        continue
    entry=post[n,source,record]
    assert pd.Timestamp(entry.timestamp_utc)==pd.Timestamp(ts,tz='UTC') and initial==entry.initial_ci_result
    assert entry.after_later_pass==bool(when and ts>when)
    assert entry.tied_with_later_pass==(ts==when)
    counts['no_later_pass' if not when else 'before_pass' if ts<when else 'after_pass' if ts>when else 'tied']+=1
 assert sum(counts.values())==z.post_ci_review_comment_count==h.post_ci_review_comment_count
 assert counts['after_pass']==h.reviews_after_later_pass and counts['tied']==h.reviews_tied_with_later_pass
 totals['post']+=sum(counts.values())
 rows.append(dict(change_number=n,initial_ci_result=initial,any_later_pass=bool(later),later_pass_ps1=bool(wins),ps1_rerun=bool(runs),next_ps1_pass=bool(runs and runs[0][2]=='PASSED'),ps1_rerun_events=len(runs),passed_rerun_events=wins,post_comments=sum(counts.values()),comments_before_later_pass=counts['before_pass'],comments_after_later_pass=counts['after_pass'],comments_tied_with_later_pass=counts['tied'],comments_without_later_pass=counts['no_later_pass'],reports_with_comments_after_later_pass=counts['after_pass']>0))
assert totals['post']==len(post)
print(totals)
rr=pd.DataFrame(rows)
summaries=[]
for sample,subset,path in [('first_200',rr[rr.change_number.isin(ids0)],samp/'h3'),('all',rr,out)]:
 values={}
 for initial,k in subset.groupby(CI):
    summaries.append(dict(dataset=sample,initial_ci_result=initial,reports=len(k),**k.drop(columns=['change_number',CI]).sum().to_dict()))
    values[initial]=k.post_comments.to_numpy()
    g=pd.read_csv(path/'ci_groups.csv').set_index(CI).loc[initial]
    assert (g.reports,g.total_comments,g.with_feedback)==(len(k),sum(values[initial]),sum(values[initial]>0))
    assert np.isclose(g['mean'],np.mean(values[initial])) and g['median']==np.median(values[initial])
 f=values['FAILED'];p=values['PASSED']
 diffs=f[:,None]-p
 w,l,t=[np.count_nonzero(x) for x in (diffs>0,diffs<0,diffs==0)]
 print(sample,'wins losses ties',w,l,t)
 stat=pd.read_csv(path/'mann_whitney.csv').iloc[0]
 assert stat.u_failed==w+t/2 and stat.u_passed==l+t/2
 assert np.isclose(stat.rank_biserial_failed_minus_passed,(w-l)/diffs.size)
 assert np.isclose(stat.rate_difference_pp,100*((f>0).mean()-(p>0).mean()))
print(pd.DataFrame(summaries).to_string(index=False))
pd.DataFrame(summaries).to_csv(out/'follow_up_summary.csv',index=False)
pd.DataFrame(reruns).to_csv(out/'ps1_reruns.csv',index=False)

PY
````

## 646. Command · completed · exit 0

````text
set -e
for dataset in all first_200; do
 root="data/analysis/$dataset"
 res="$TMPDIR/gerrit-h3.mvbrW7rvMU/$dataset"
 .venv/bin/python analyze_h3.py --csv "$root/analysis_dataset.csv" --output-dir "$res" > "$res.log"
 for f in "$res"/*.csv; do cmp "$f" "$root/h3/$(basename "$f")"; done
 if [ "$dataset" = all ]; then
   for f in "$res"/*.png; do cmp "$f" "$root/h3/$(basename "$f")"; done
 fi
 echo "Reproduced $dataset"
done
````

## 647. Assistant update

````text
Of 2,166 comments after an initial failure, 1,753 came after a later successful check. Of 322 initially failing reports with a completed rerun on patch set 1, 218 passed on the first rerun and 271 eventually passed there. I found a useful pair of related StarlingX changes where the reviewers discussed configuration behavior despite different initial CI outcomes.
````

## 648. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
for n in [1012318,1010162,1014218,1014217,1013609,1015028]:
 data=raw(n)
 print(n,data['detail']['project'],data['detail']['subject'],data['detail'].get('topic'))
 byid={p['id']:p for l in data['comments'].values() for p in l}
 for row in v[v.change_number==n].itertuples():
    p=byid[row.record_id]
    print(p['id'],p['author'].get("name",""), str(p.get('patch_set')),"after" if row.after_later_pass else 'before',row.text[:92].replace('\n',' '))
 print('other',[(p['updated'][:16],p['message'][:100]) for p in byid.values() if p['id'] not in set(v[v.change_number==n].record_id) and p['author'].get('name')!='Zuul'][:4])
print('percents')
for i,j in [(1753,2166),(348,2166),(65,2166),(724,840),(271,840),(271,322),(218,322),(317,508),(2281,3730),(4034,5896),(14,16),(14,39),(13,16),(411,2478),(270,350),(884,4202)]:print(i,j,round(i/j*100,2))
print('time',((pd.to_datetime(a.closed_utc,utc=True)-pd.to_datetime(a[TIME],utc=True,format='mixed')).dt.total_seconds()<0).sum())
PY
````

## 649. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
for n in (1012318,1014218,1010162):
 doc=raw(n)
 for p in sum(doc['comments'].values(),[]):
    if p.get('in_reply_to') in ['c0bfa890_c888bb87','5bdea359_3b42148f','eee4e94c_c716d5dc']:
        print(n,p['id'],p['in_reply_to'],p['updated'],p['message'][:350])
print('schema',open(samp/'h3'/'discussion_review.csv').readline())
print(a.loc[a.change_number.isin([1012318,1014218,1014217,1013609,1010162,1015028]),['change_number',TIME,'first_later_pass_utc',POST,'reviews_after_later_pass','initial_job_issues']].to_string(index=False))
PY
````

## 650. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
notes={
"1924cc54_24791ee2":("other","How to split the client and manager changes."),
"72f30c7e_f3a77667":("other","Questions a compatibility check on service versions."),
"c0bfa890_c888bb87":("initial_failure","Cites the failed PEP8 job and F401 for an unused import. Other initial job failures have no diagnosis here."),
"c84cdbc4_174a3446":("other","Asks whether this change needs release notes."),
"02769f9b_d9a81403":("unclear","Brief approval after updates, no specific topic."),
"ea22a61a_6cfa1a77":("other","Requests another removal on the revised patch."),
"77a24ce8_9ef0ca33":("other","Suggests changing the pre_live_migration signature."),
"6bbb86ae_26437bbf":("later_ci","Calls out tox after new failures on patch set 2, several days after its first pass."),
"cf4617fe_64fd3525":("later_ci","Links the tox issue in that later discussion."),
"f08f12ce_5c915b3f":("other","Links the follow-up change for the revised code."),
"9da080ef_9972dd85":("other","Links the follow-up on a separate comment thread."),
"eee4e94c_c716d5dc":("other","Requests symmetric exclusion between config and config_json. The author separately described a dependency fetch issue."),
"831a908d_6c10f439":("other","Confirms the configuration validation fix."),
"5c26ccfe_22c20efe":("other","Asks for regression coverage for the removed multipath check without referring to the failed job."),
"abdb407d_1cdb294a":("other","Points to a separate regression test."),
"31aab9b8_d3a3f3b2":("unclear","Acknowledgment links the earlier removal without discussing the job."),
"338a863e_6f8ba607":("other","Discusses backport order without explicitly mentioning a job."),
"5bdea359_3b42148f":("initial_nonvoting_job","Names the validation job and questions why its failure did not block the passing check."),
"68fe5660_f9a34f58":("initial_nonvoting_job","Explains the non-voting policy and how the cherry-pick reference is generated."),
"5fc724bc_35193601":("other","Explains reapplying the cherry-pick for provenance."),
"3efdd667_851fe324":("later_ci","Mentions a later recheck after new tox releases."),
"e65f99a2_06a85bc1":("other","Proposes parameterized tests to identify failing inputs more clearly."),
"b995f120_dccf8459":("later_ci","Mentions PEP8 after patch set 2 failed. Patch set 1 passed."),
"d9ba8ae8_8b2c16df":("other","Remove a hard-coded source line number from documentation."),
"bc8944aa_e3eb59dd":("other","Clarify which services use a particular socket naming convention.")}
sample=v[v.change_number.isin([1012318,1014218,1015028,1010162,1013609,1014217])].copy()
assert set(sample.record_id)==set(notes) and len(sample)==len(notes)
sample["manual_label"]=[notes[x][0] for x in sample.record_id]
sample["reason"]=[notes[x][1] for x in sample.record_id]
mapping=a.set_index('change_number').url
sample['url']=[f"{mapping.loc[t.change_number]}/comment/{t.record_id}/" for t in sample.itertuples()]
for z in sample.itertuples():
 assert z.record_id in {p['id'] for lst in raw(z.change_number)['comments'].values() for p in lst}
sample.to_csv(out/'discussion_review.csv',index=False)
print(sample.groupby([CI,'change_number']).size())
print('counts',v.timestamp_utc.nunique(),len(v),a.loc[a[CI]=='FAILED','ps1_check_result_count'].sum())
print('sample missing',r0.initial_ci_missing_reason.value_counts().to_dict())
print('CI',pd.read_csv(out/'ci_groups.csv').to_string(index=False))
PY
````

## 651. File edit · completed

````text
add $PROJECT/data/analysis/all/h3/findings.md
````

## 652. Command · completed · exit 0

````text
(find data/analysis data/validation -type f ! -path 'data/analysis/all/h3/*' -exec shasum -a 256 {} +; shasum -a 256 classify_comments.py analyze_h3.py prepare_dataset.py) | sort
````

## 653. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import pandas as pd,numpy as np,collections,csv,json,re
from collections import Counter,defaultdict
d=Path('data/analysis/all')
samp=d.parent/'first_200'
out=d/'h3'
tmp=Path('$TMPDIR/gerrit-h3.mvbrW7rvMU')
CI="initial_ci_result"; POST="post_ci_review_comment_count"; M="review_comment_count"; TIME="initial_ci_timestamp_utc"
def read3(path):
 r=pd.read_csv(path/'analysis_dataset.csv')
 h=pd.read_csv(path/'h3'/'ci_history.csv')
 v=pd.read_csv(path/'h3'/'post_ci_reviews.csv')
 a=h.merge(r[['change_number','status','subject','closed_utc','latest_patch_set_number',M,'ps1_check_result_count']],on='change_number',validate='one_to_one')
 return r,a,v
r,a,v=read3(d)
r0,a0,v0=read3(samp)
ids0=set(r0.change_number)
def raw(n):return json.loads(Path(f'data/{n}.json').read_text())
def case(*ids,limit=260,ci=8):
 for n in ids:
    ci=6
    rec=a.set_index('change_number').loc[n]
    ev=raw(n)
    print(n,rec.project,rec.subject,rec.status,rec[CI],rec[POST],rec['first_later_pass_utc'],rec['first_later_pass_patch_set'])
    rows=[]
    for m in ev['detail']['messages']:
        t=m['message']; tag=m.get('tag',''); ps=m.get('_revision_number')
        if re.search(r'^Build (failed|succeeded) \(check pipeline\)',t,re.M) and tag=='autogenerated:zuul:check' and m.get('author',{}).get('_account_id')==22348:
            issues=' '.join(z.split()[1]+':'+z.split(' : ')[-1].split(' in ')[0]+(' NV' if '(non-voting)' in z else '') for z in t.splitlines() if z.startswith('- ') and ' : ' in z and not re.search(' : (SUCCESS|SKIPPED)',z))
            if ci>0:rows.append((m['date'][:19],ps,'CI','FAIL' if 'Build failed (' in t else 'PASS',issues[:220]))
        elif 'recheck' in t.lower() and not tag and 'Build' not in t:
            rows.append((m['date'][:19],ps,'rerun','', t[:120]))
    for z in v[v.change_number==n].itertuples():
       rows.append((z.timestamp_utc[:19],z.patch_set,z.record_id, 'after' if z.after_later_pass else '-',z.text[:limit]))
    for dt,ps,i,label,tx in sorted(rows,key=lambda v:v[0]):
        if i=='CI':
            if ci<=0: continue
            ci-=1
        print(dt,ps,i,label,' '.join(tx.split()))
from PIL import Image
md=(out/'findings.md').read_text()
refs=re.findall(r'\]\(([^)]+)\)',md)
for url in refs:
 if not url.startswith("https:"):
    assert (out/url).is_file(),url
 else:
    match=re.fullmatch(r'https://review.opendev.org/c/([^+]+)/\+/(\d+)(?:/comment/([^/]+)/)?',url)
    proj,n,cmt=match.groups()
    doc=raw(n)
    assert proj==doc['detail']['project']
    if cmt: assert cmt in {p['id'] for l in doc['comments'].values() for p in l}
print('verified references',len(refs))
for p in out.glob('*.png'):
 with Image.open(p) as im:
    print(p.name,im.size,im.info['dpi'])
    im.verify()
for f in sorted(out.glob('*.csv')): print(f.name,len(pd.read_csv(f)))
for root,rs in [(samp,r0),(d,r)]:
 print(root,rs[CI].value_counts().to_dict())
assert len(pd.read_csv(out/'ps1_reruns.csv').query("initial_ci_result=='FAILED' and rerun_result=='PASSED'"))==317
print("all files verified")
PY
````

## 654. Assistant reply

````text
## H3 — Full dataset results

**Initially failing reports received slightly more feedback after CI.** The difference is statistically significant in the full dataset, although the effect size remains small.

### 1. Comparison with the initial sample

| Metric | First 200 | Full dataset |
|---|---:|---:|
| Initially failed | 39 | 840 |
| Initially passed | 126 | 2,478 |
| Missing CI results | 35 | 884 |
| Failed group mean | 0.82 | 2.58 |
| Passed group mean | 0.75 | 1.51 |
| Failed receiving feedback | 28.2% | **41.7%** |
| Passed receiving feedback | 27.8% | **36.6%** |
| Mann–Whitney p-value | 0.88125 | **0.00214** |
| Rank-biserial correlation | −0.013 | **0.062** |

The feedback rate difference was **5.06 percentage points**, with a 95% confidence interval of 1.26–8.92 points. Both groups had a median of zero comments.

All 884 missing results were excluded from the statistical comparison.

![Post-CI feedback rates](./data/analysis/all/h3/feedback_rates.png)

### 2. When were comments posted after failure?

Of the 2,166 qualifying comments following an initial failure:

| Timing | Comments | Percentage |
|---|---:|---:|
| Before a subsequent successful check | 348 | 16.1% |
| After a subsequent successful check | 1,753 | **80.9%** |
| No subsequent success recorded | 65 | 3.0% |

The original sample showed a similar pattern at 78.1%.

### 3. How often did reruns succeed?

Of the 840 initially failing reports:

- **724 (86.2%)** eventually passed on some patch set.
- **322** had another completed check on patch set 1.
- **218 (67.7%)** of those passed their first rerun.
- **271 (84.2%)** eventually passed on that same patch set.

A successful rerun alone cannot establish whether the original failure involved infrastructure, intermittent tests or another cause.

### 4. What reviewers actually discussed

I examined 25 comments across six selected reports.

**Directly discussing a failure — [Nova 1012318](https://review.opendev.org/c/openstack/nova/+/1012318)**

A reviewer explicitly identified an unused import responsible for a PEP8 failure. Other comments addressed compatibility and release notes.

**Comparable changes with different CI outcomes — StarlingX**

These two reports shared the same project, author, reviewer and development series.

| Report | Initial CI | Comments | Discussion |
|---|---|---:|---|
| [1014218](https://review.opendev.org/c/starlingx/config/+/1014218) | Failed | 2 | Configuration validation |
| [1014217](https://review.opendev.org/c/starlingx/config/+/1014217) | Passed | 2 | Documentation and socket naming |

On the failing report, the author explicitly described a network disconnect while fetching a dependency. The reviewers subsequently discussed configuration behavior. Both changes generated similar amounts of feedback.

**Passing CI with failure-related discussion — [Nova 1010162](https://review.opendev.org/c/openstack/nova/+/1010162)**

The overall check passed despite a failed non-voting backport validation job. Reviewers explicitly discussed that failure.

### 5. Saved results

- [Concise findings and case studies](./data/analysis/all/h3/findings.md)
- [Feedback rate figure](./data/analysis/all/h3/feedback_rates.png)
- [Post-CI box plot](./data/analysis/all/h3/post_ci_boxplot.png)
- [Statistical test and effect size](./data/analysis/all/h3/mann_whitney.csv)
- [Group statistics](./data/analysis/all/h3/ci_groups.csv)
- [Follow-up check statistics](./data/analysis/all/h3/follow_up_summary.csv)
- [Same-patch-set reruns](./data/analysis/all/h3/ps1_reruns.csv)
- [Discussion review](./data/analysis/all/h3/discussion_review.csv)

### Conclusion

**H3 receives limited support.** Initial CI failure is associated with slightly more subsequent feedback. However, 80.9% of the failed group's comments came after a successful check, and the discussions demonstrate that reviewers often address other topics.

Initially failing reports also remained open longer after CI, with a median of 172 hours versus 96 hours. This difference in opportunity for discussion is worth mentioning in the final report.

All six H3 tests passed. I independently verified the timestamps and counts against the raw JSON and reproduced the generated results. Previous analyses, samples and the classifier remain unchanged. Git was left untouched.
````

## 655. Prompt

````text
After you've finished H3, lets bring the results together into a short REPORT.md in the repo root. Keep it under 850 words and focus on why some reports get so many comments. Use the full month, include a short methods section and a small table comparing H1, H2 and H3. Explain the practical size of each result and its limitations. Use a few contrasting real cases with direct OpenDev links and concrete details from the discussions, including at least one high-comment report. Keep it readable and avoid causal claims based on timing alone.

Use relative links to results/figures/comment_ranges.png and results/h2/revision_feedback.png for the visuals. Use only the full dataset numbers and check them against the saved CSVs. Leave the README, archives, Git, and publishing to me, and don't change the scripts or rerun the analysis for this step.
````

## 656. Assistant update

````text
I’ll check the full-month CSVs and discussion records, then write `REPORT.md` with the two requested visuals. I’ll keep this step to the report and won’t rerun any analysis.
````

## 657. Command · completed · exit 0

````text
pwd; ls -l REPORT.md 2>/dev/null || true; ls -l results/figures results/h1 results/h2 results/h3; ls data/analysis/all/{figures,h1,h2,h3}; cat data/analysis/all/h1/{correlation,size_groups}.csv data/analysis/all/h2/{correlation,patch_set_groups,revision_feedback,timing_summary}.csv data/analysis/all/h3/{ci_groups,mann_whitney,follow_up_summary}.csv
````

## 658. Command · completed · exit 0

````text
cat results/figures/{descriptive_statistics,concentration,comment_ranges}.csv results/h1/sensitivity.csv results/h2/status_correlations.csv; head -3 data/analysis/all/h2/report_timing.csv; head -1 data/analysis/all/h2/event_timeline.csv; head -1 data/analysis/all/h3/discussion_review.csv; ls -l results
````

## 659. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
import csv
from pathlib import Path
d = Path('data/analysis/all')
ids = {'1012567','1014016','1008081','1004042','1012318','1014218','1010162','1009873'}
for file in ['analysis_dataset.csv','h2/report_timing.csv','h2/event_timeline.csv','h3/discussion_review.csv']:
 with open(d/file) as f:
  for v in csv.DictReader(f):
   if v['change_number'] not in ids: continue
   if file=='analysis_dataset.csv':
    print(*(v[k] for k in ('change_number','total_lines_changed','latest_patch_set_number','review_comment_count','reviewer_reply_count','initial_ci_result','post_ci_review_comment_count','url')))
   if file=='h2/report_timing.csv' and v['change_number']=='1004042':print(v)
   if 'timeline' in file and v['record_id'] in ['19dea437_fbf71462','77434999_a045402d','5eb77b9f_5533c4d2','0f4ae38f_1cf5e233','dd11d55d_7e299b32','b212e23a_869dac57','563cd281_0c04b4e1','a6cfd454_a5af1602','eb63741b_c1b7ec49','39817ba7_79761dda']:print(v['change_number'],v['record_id'],v['event'],v['patch_set'],v['text'][:425])
   if 'discussion' in file and v['record_id'] in ['c0bfa890_c888bb87','5bdea359_3b42148f','eee4e94c_c716d5dc']:print(v['url'],v['text'][:320])
PY
cat results/h1/sensitivity_groups.csv | head -6
for file in figures/comment_ranges.png h2/revision_feedback.png figures/descriptive_statistics.csv figures/concentration.csv h1/size_groups.csv h1/correlation.csv h2/correlation.csv h2/patch_set_groups.csv h3/ci_groups.csv h3/mann_whitney.csv; do cmp "results/$file" "data/analysis/all/$file" || exit 1; done
echo "Result copies match the full-month files."
````

## 660. Assistant update

````text
The saved figures and summary CSVs match the full-month outputs. I’ll use the 416- and 417-line StarlingX changes to show why similar-sized changes can draw very different discussions, and the 241-comment Nova proposal to show how much of a long review can be back-and-forth.
````

## 661. File edit · completed

````text
add $PROJECT/REPORT.md
````

## 662. Command · completed · exit 0

````text
wc -w REPORT.md; cat REPORT.md
````

## 663. File edit · completed

````text
update $PROJECT/REPORT.md
````

## 664. Command · completed · exit 0

````text
.venv/bin/python - <<'PY'
from pathlib import Path
import re,csv
md=Path('REPORT.md').read_text()
assert len(md.split()) < 850
assert re.findall(r'!\[.*?\]\(([^)]*)\)',md) == ['results/figures/comment_ranges.png','results/h2/revision_feedback.png']
links=re.findall(r'\]\(([^)]+)\)',md)
d=Path('data/analysis/all')
with (d/'analysis_dataset.csv').open() as f: changes={r['url'] for r in csv.DictReader(f)}
with (d/'h2/event_timeline.csv').open() as f: keys={(r['change_number'],r['record_id']) for r in csv.DictReader(f)}
for link in links:
 if link.startswith('https://'):
    base,_,c=link.partition('/comment/')
    assert base in changes, link
    if c: assert (base.split('/')[-1],c.strip('/')) in keys, link
 else:
    p=Path(link)
    assert p.is_file()
    assert p.read_bytes()==(d/p.relative_to('results')).read_bytes()
print(len(md.split()),'words,',len(links),'links checked against saved files and event records')
PY
````

## 665. Assistant reply

````text
Created [REPORT.md](./REPORT.md) in the repository root.

The 675-word report includes the methods, H1–H3 comparison table, both requested visuals, contrasting OpenDev case studies, and limitations around causality.

I verified the figures and statistics against the saved full-month CSVs and checked all 18 links against local files and discussion records.

No analysis was rerun. Scripts, README, archives, Git and publishing were left untouched.
````
