# Review discussions on OpenDev

Why do some changes attract so many comments? This study covers 4,202 public Gerrit changes closed in November 2026. The 149 most discussed changes accounted for 3,781 of the 7,550 posts classified as reviewer feedback.

[Read the short report](REPORT.md) · [Browse the charts and tables](results/) · [Download the discussions](discussions.zip)

The [Codex CLI session](ai-sessions/codex-cli.md) includes 24 prompts, 24 replies, 90 progress updates and 527 tool actions in order.

![Share of reports and comments by number of review comments per report](results/figures/comment_ranges.png)

## Reproduce the results

Run the commands from the repository root in a fresh checkout. Python 3.12 or later is required by the pinned dependencies. The analysis was tested with Python 3.15.2 on macOS.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -q
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell. The remaining commands work on both platforms.

### Use the saved discussions

[discussions.zip](discussions.zip) contains the change manifest and one JSON file per change. Extraction writes to `data/`. Use a fresh checkout to avoid overwriting another collection. Once the dependencies are installed, this path needs no network access.

```sh
python -m zipfile -e discussions.zip .
python classify_comments.py
python prepare_dataset.py --csv data/analysis/all/report_counts.csv
python visualize_comments.py --csv data/analysis/all/report_counts.csv
python analyze_h1.py --csv data/analysis/all/analysis_dataset.csv --spec-sensitivity
python analyze_h2.py --csv data/analysis/all/analysis_dataset.csv --by-status
python analyze_h3.py --csv data/analysis/all/analysis_dataset.csv
```

Use the explicit CSV paths above for the full month. The hypothesis scripts default to the original 200-report sample. The commands above write to `data/analysis/all/` and leave the saved results in `results/` untouched.

Check the totals after processing. The manifest contains 3,554 merged and 648 abandoned changes. The classifier should count 7,550 review comments from 82,077 records. The CI comparison uses 3,318 reports with a completed first-patch-set check.

| Output | What to inspect |
|---|---|
| `classified_comments.csv` | Each message and comment, its classification and the reason for that decision |
| `report_counts.csv` | One row for every change, including changes with zero qualifying comments |
| `analysis_dataset.csv` | Change size, patch sets, closure times and the first completed Zuul check |
| [figures](results/figures/) | Distribution, percentiles and concentration |
| [h1](results/h1/) | Final change size and the comparison excluding repositories ending in `-specs` |
| [h2](results/h2/) | Upload history and comparisons by closure status |
| [h3](results/h3/) | Feedback after the initial continuous integration (CI) result |

The H3 script generates the primary comparison, a CI history for each eligible change and a list of comments posted after the initial result. Three supplementary tables are included in the repository. [Rerun events](results/h3/ps1_reruns.csv) list subsequent completed checks on patch set 1. [Follow-up totals](results/h3/follow_up_summary.csv) separate the first 200 reports from the full month. [Case notes](results/h3/discussion_review.csv) describe 25 comments from six selected discussions and link to the original posts.

### Collect fresh data from OpenDev

To use the public [Gerrit REST API](https://review.opendev.org/Documentation/rest-api.html), start in a separate checkout with the dependencies installed and an empty `data/` directory. Run these two commands in place of the ZIP extraction step, then continue with `python classify_comments.py`.

```sh
python list_changes.py
python download_changes.py
```

The listing script paginates through changes and checks the merge timestamp or latest abandonment event against November 1 through November 30 UTC. Later updates can move a change outside a last-updated search window. A fresh collection can differ if changes were reopened or received new comments.

The downloader takes several hours. Rerun it to resume after an interruption. It skips complete JSON files, retries transient failures and pauses between requests. For a quick check, `python fetch_change.py 996822` downloads one example. Each file stores the timeline in `detail.messages` and published comments in `comments`. An older file also has a top-level copy of the timeline, which the classifier ignores.

### Check the data and reproduce validation

The audit compares the full export with the raw records and checks the first 200 reports separately. Run it after the full analysis.

```sh
python classify_comments.py --limit 200
python prepare_dataset.py --csv data/analysis/first_200/report_counts.csv
python audit_dataset.py
```

To check the revised classifier against the 100 reports used during development, keep the saved discussions and the 200-report output above, then run the following commands.

```sh
python -m zipfile -e results/validation/development_inputs.zip .
python validate_comments.py --output-dir data/validation/unseen_100/recheck
```

The final evaluation uses a different 100 reports. Its archive contains the selected discussions, frozen code and reference labels. Extract it into its own directory so its inputs stay separate from the working dataset.

```sh
python -m zipfile -e results/validation/final_100_replay.zip data/replay
cd data/replay
python final_validation.py score --output-dir data/validation/final_100/replay
cd ../..
```

The scorer checks the archived inputs and requires a new output directory for every run. The reference labels stay fixed across runs.
