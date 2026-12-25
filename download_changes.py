"""Download one JSON file per change in a CSV, skipping complete files on reruns."""

import argparse
import csv
import json
import time
from itertools import islice
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from fetch_change import fetch_change, save_change
from list_changes import OUTPUT as DEFAULT_CSV


class DownloadSession(requests.Session):
    def __init__(self):
        super().__init__()
        retries = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=(408, 429, 500, 502, 503, 504),
            respect_retry_after_header=True,
            raise_on_status=False,  # Let get_json surface the final HTTP status.
        )
        self.mount("https://", HTTPAdapter(max_retries=retries))

    def get(self, url, **kwargs):
        # Space out both the detail and comments requests, even on fast connections.
        time.sleep(1)
        return super().get(url, **kwargs)


def is_complete(change, number):
    if not isinstance(change, dict):
        return False
    detail = change.get("detail")
    return (
        isinstance(detail, dict)
        and detail.get("_number") == number
        and isinstance(detail.get("messages"), list)
        and isinstance(change.get("comments"), dict)
    )


def already_saved(path, number):
    try:
        return is_complete(json.loads(path.read_text(encoding="utf-8")), number)
    except (FileNotFoundError, ValueError):
        return False


def download(csv_path, limit=None):
    with csv_path.open(encoding="utf-8-sig", newline="") as file:
        rows = islice(csv.DictReader(file), limit)
        numbers = [int(row["change_number"]) for row in rows]

    started = time.monotonic()
    saved = skipped = size = 0
    failed = []
    with DownloadSession() as session:
        for index, number in enumerate(numbers, 1):
            output = csv_path.parent / f"{number}.json"
            progress = f"[{index}/{len(numbers)}] {number}"
            if already_saved(output, number):
                skipped += 1
                print(f"{progress} skipped (already saved)", flush=True)
                continue

            try:
                change = fetch_change(number, session=session)
                if not is_complete(change, number):
                    raise ValueError("Incomplete or mismatched Gerrit response")
            except (requests.RequestException, ValueError) as error:
                failed.append(number)
                print(f"{progress} failed: {error}", flush=True)
                if isinstance(error, requests.HTTPError) and error.response.status_code == 429:
                    raise SystemExit("OpenDev is still rate limiting requests. Rerun later to resume.")
                continue

            save_change(change, output)
            saved += 1
            file_size = output.stat().st_size
            size += file_size
            status = change["detail"].get("status", "")
            print(f"{progress} {status} saved ({file_size / 1024:.1f} KiB)", flush=True)

    elapsed = time.monotonic() - started
    print(f"Saved {saved}, skipped {skipped}, failed {len(failed)} in {elapsed:.1f}s")
    print(f"New files: {size:,} bytes")
    if failed:
        raise SystemExit(f"Rerun to retry failed changes: {failed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--csv", type=Path, default=DEFAULT_CSV, help="Input CSV. JSON files go in the same folder."
    )
    parser.add_argument(
        "--limit", type=int, help="Process only the first N rows, including existing files"
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit <= 0:
        parser.error("--limit must be positive")
    try:
        download(args.csv, args.limit)
    except KeyboardInterrupt:
        parser.exit(130, "\nInterrupted. Rerun the same command to resume.\n")
    except (OSError, KeyError, ValueError, csv.Error) as error:
        parser.exit(1, f"Download stopped: {error}\n")


if __name__ == "__main__":
    main()
