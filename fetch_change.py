import argparse
import json
from pathlib import Path

import requests


def fetch_change(change_number: int) -> dict:
    url = f"https://review.opendev.org/changes/{change_number}"
    change = {}
    with requests.Session() as session:
        session.headers["Accept"] = "application/json"
        for endpoint in ("detail", "messages", "comments"):
            response = session.get(f"{url}/{endpoint}", timeout=30)
            response.raise_for_status()
            # Gerrit prefixes JSON responses with an anti-XSSI line.
            change[endpoint] = json.loads(response.content.removeprefix(b")]}'\n"))
    return change


def main():
    parser = argparse.ArgumentParser(description="Download one OpenDev Gerrit change as JSON.")
    parser.add_argument("change_number", type=int, help="Gerrit change number, e.g. 996822")
    args = parser.parse_args()
    if args.change_number <= 0:
        parser.error("change_number must be positive")

    output = Path("data") / f"{args.change_number}.json"
    try:
        change = fetch_change(args.change_number)
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(change, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except (requests.RequestException, json.JSONDecodeError, OSError) as error:
        parser.exit(1, f"Could not save change {args.change_number}: {error}\n")

    print(f"Saved {output}")


if __name__ == "__main__":
    main()
