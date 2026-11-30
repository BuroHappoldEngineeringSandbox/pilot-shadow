"""Minimal GitHub REST client with the pilot's retry rule.

Every call retries network errors and 5xx responses: 5 attempts, exponential
backoff from 2 s capped at 60 s. A 4xx is returned to the caller, not retried,
because it is an answer (409 on a stale sha is how compare-and-swap reports a race).
"""

import json
import os
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
ATTEMPTS = 5


class ApiError(Exception):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {body[:300]}")
        self.status = status


def request(method, path, body=None):
    token = os.environ["GH_TOKEN"]
    data = json.dumps(body).encode() if body is not None else None
    delay = 2
    for attempt in range(1, ATTEMPTS + 1):
        req = urllib.request.Request(f"{API}/{path}", data=data, method=method)
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                payload = response.read()
                return json.loads(payload) if payload else None
        except urllib.error.HTTPError as error:
            text = error.read().decode(errors="replace")
            if error.code < 500 or attempt == ATTEMPTS:
                raise ApiError(error.code, text) from error
            print(f"::warning::{method} {path}: HTTP {error.code}, attempt {attempt} of {ATTEMPTS}")
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == ATTEMPTS:
                raise
            print(f"::warning::{method} {path}: {error}, attempt {attempt} of {ATTEMPTS}")
        time.sleep(delay)
        delay = min(delay * 2, 60)
    raise AssertionError("unreachable")
