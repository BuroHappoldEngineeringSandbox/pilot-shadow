"""Publish step: write the heartbeat to the state branch, alert on any failure.

Runs in the publish job, which holds the write token and runs no BHoM code.
Inputs come from the environment, set by the workflow.
"""

import base64
import datetime
import json
import os
import sys
import time

from github_api import ApiError, request

STATE_BRANCH = "state"
ALERT_TITLE = "Pilot alert"
CAS_ATTEMPTS = 5


def main():
    repo = os.environ["REPO"]
    now = datetime.datetime.now(datetime.timezone.utc)
    results = {
        "plan": os.environ.get("PLAN_RESULT", ""),
        "build": os.environ.get("BUILD_RESULT", ""),
        "validate": os.environ.get("VALIDATE_OUTCOME", "") or "skipped",
    }
    healthy = results["plan"] == "success" and results["build"] == "success" and results["validate"] == "success"
    record = {
        "run_id": int(os.environ["RUN_ID"]),
        "run_attempt": int(os.environ["RUN_ATTEMPT"]),
        "event": os.environ["EVENT"],
        "mode": os.environ.get("MODE", ""),
        "publish_started_at": now.isoformat(timespec="seconds"),
        "results": results,
        "healthy": healthy,
    }
    print(json.dumps(record))

    errors = []
    if not healthy:
        try:
            raise_alert(repo, record)
        except Exception as error:
            errors.append(f"alert failed: {error}")
    try:
        append_heartbeat(repo, now, record)
    except Exception as error:
        errors.append(f"heartbeat failed: {error}")

    for error in errors:
        print(f"::error::{error}")
    if not healthy:
        print(f"::error::run unhealthy: {results}")
    return 0 if healthy and not errors else 1


def append_heartbeat(repo, now, record):
    ensure_state_branch(repo)
    path = f"heartbeat/{now:%Y-%m-%d}.jsonl"
    line = json.dumps(record, sort_keys=True) + "\n"
    for attempt in range(1, CAS_ATTEMPTS + 1):
        sha, existing = read_file(repo, path)
        body = {
            "message": f"heartbeat: run {record['run_id']}",
            "content": base64.b64encode((existing + line).encode()).decode(),
            "branch": STATE_BRANCH,
        }
        if sha:
            body["sha"] = sha
        try:
            request("PUT", f"repos/{repo}/contents/{path}", body)
            return
        except ApiError as error:
            if error.status not in (409, 422) or attempt == CAS_ATTEMPTS:
                raise
            print(f"::warning::heartbeat compare-and-swap lost a race, re-reading (attempt {attempt})")
            time.sleep(attempt)


def ensure_state_branch(repo):
    try:
        request("GET", f"repos/{repo}/git/ref/heads/{STATE_BRANCH}")
        return
    except ApiError as error:
        if error.status != 404:
            raise
    default = request("GET", f"repos/{repo}")["default_branch"]
    head = request("GET", f"repos/{repo}/git/ref/heads/{default}")["object"]["sha"]
    try:
        request("POST", f"repos/{repo}/git/refs", {"ref": f"refs/heads/{STATE_BRANCH}", "sha": head})
    except ApiError as error:
        if error.status != 422:
            raise


def read_file(repo, path):
    try:
        data = request("GET", f"repos/{repo}/contents/{path}?ref={STATE_BRANCH}")
    except ApiError as error:
        if error.status == 404:
            return None, ""
        raise
    return data["sha"], base64.b64decode(data["content"]).decode()


def raise_alert(repo, record):
    run_url = f"https://github.com/{repo}/actions/runs/{record['run_id']}"
    comment = f"Run {run_url} (mode `{record['mode']}`, event `{record['event']}`): {record['results']}"
    issue = find_alert_issue(repo)
    if issue is None:
        request("POST", f"repos/{repo}/issues", {"title": ALERT_TITLE, "body": comment})
        return
    if issue["state"] == "closed":
        request("PATCH", f"repos/{repo}/issues/{issue['number']}", {"state": "open"})
    request("POST", f"repos/{repo}/issues/{issue['number']}/comments", {"body": comment})


def find_alert_issue(repo):
    page = 1
    while True:
        issues = request("GET", f"repos/{repo}/issues?state=all&per_page=100&page={page}")
        for issue in issues:
            # Public repo: anyone can open an issue with this title, so match the bot's own.
            if ("pull_request" not in issue and issue["title"] == ALERT_TITLE
                    and issue["user"]["login"] == "github-actions[bot]"):
                return issue
        if len(issues) < 100:
            return None
        page += 1


if __name__ == "__main__":
    sys.exit(main())
