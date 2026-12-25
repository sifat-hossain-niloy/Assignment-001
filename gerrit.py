import json

import requests


BASE_URL = "https://review.opendev.org"


def get_json(session: requests.Session, path: str, params=None):
    response = session.get(
        BASE_URL + path, params=params, headers={"Accept": "application/json"}, timeout=60
    )
    response.raise_for_status()
    # Gerrit prefixes JSON responses with an anti-XSSI line.
    return json.loads(response.content.removeprefix(b")]}'\n"))
