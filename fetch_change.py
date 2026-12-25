import argparse
import json
from contextlib import nullcontext
from pathlib import Path

import requests

from gerrit import get_json


def fetch_change(change_number: int, session: requests.Session | None = None) -> dict:
    path = f"/changes/{change_number}"
    with (nullcontext(session) if session is not None else requests.Session()) as client:
        return {
            "detail": get_json(client, f"{path}/detail"),
            "comments": get_json(client, f"{path}/comments"),
        }


def save_change(change: dict, output: Path):
    output.parent.mkdir(parents=True, exist_ok=True)
    # Only a fully written file should be visible as a completed download.
    temp = output.with_suffix(".json.part")
    temp.write_text(json.dumps(change, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(output)


def main():
    parser = argparse.ArgumentParser(description="Download one OpenDev Gerrit change as JSON.")
    parser.add_argument("change_number", type=int, help="Gerrit change number, e.g. 996822")
    args = parser.parse_args()
    if args.change_number <= 0:
        parser.error("change_number must be positive")

    output = Path("data") / f"{args.change_number}.json"
    try:
        save_change(fetch_change(args.change_number), output)
    except (requests.RequestException, json.JSONDecodeError, OSError) as error:
        parser.exit(1, f"Could not save change {args.change_number}: {error}\n")

    print(f"Saved {output}")


if __name__ == "__main__":
    main()
