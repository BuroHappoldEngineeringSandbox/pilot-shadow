"""Plan one daily build: what to build, and what changed since the last run.

usage: daily_plan.py <out.json>
       daily_plan.py --fleet <daily-plan.json> <fleet.json>   (extract fleet.json for evaluation)

Runs in the plan job: pilot code and public data only. Needs GH_TOKEN, REPO,
RUN_ID. Reads, from the pilot checkout, config/daily.json and the latest
results/daily/*.json (the baseline; Component 1's map/map.json before the
first daily run). Records, per pilot-plan sections 2.1, 5.1 to 5.3:
- the installer's repo set at develop, re-read every run;
- each repo's develop head;
- every commit since the baseline head, with its pull request, head branch
  and "Depends on" links;
- the NuGet lockstep baseline.
"""

import datetime
import glob
import json
import os
import sys

from fleet_repos import read_fleet
from github_api import ApiError, request
from lockstep import fetch as fetch_lockstep
from schedule_health import slot_for
from series import depends_on_links

MAX_COMMITS = 250


def baseline(daily_dir, map_path):
    files = sorted(glob.glob(os.path.join(daily_dir, "*.json")))
    if files:
        with open(files[-1], encoding="utf-8") as handle:
            return {"source": os.path.relpath(files[-1]).replace("\\", "/"), "heads": json.load(handle)["heads"]}
    if os.path.isfile(map_path):
        with open(map_path, encoding="utf-8") as handle:
            repos = json.load(handle)["repos"]
        return {"source": f"{map_path} (Component 1 map)", "heads": {r: v["head"] for r, v in repos.items()}}
    return None


def pull_request(repo, sha):
    try:
        pulls = request("GET", f"repos/{repo}/commits/{sha}/pulls")
    except ApiError:
        return None
    merged = [p for p in pulls if p.get("merged_at") and p["base"]["ref"] == "develop"] or pulls
    return merged[0] if merged else None


def changes_since(repo, base, head):
    if base == head:
        return []
    try:
        comparison = request("GET", f"repos/{repo}/compare/{base}...{head}")
    except ApiError as error:
        return [{"sha": head, "note": f"compare failed: HTTP {error.status}"}]
    items = []
    for commit in comparison["commits"][-MAX_COMMITS:]:
        pr = pull_request(repo, commit["sha"])
        items.append({"sha": commit["sha"], "date": commit["commit"]["committer"]["date"],
                      "title": commit["commit"]["message"].splitlines()[0][:200],
                      "pr": pr["number"] if pr else None, "head_ref": pr["head"]["ref"] if pr else None,
                      "depends_on": depends_on_links(pr.get("body")) if pr else []})
    if comparison.get("status") not in ("ahead", "identical"):
        items.append({"sha": head, "note": f"develop is {comparison.get('status')} from the baseline head"})
    return items


def make_plan(config, daily_dir, map_path):
    repo, run_id = os.environ["REPO"], os.environ["RUN_ID"]
    run = request("GET", f"repos/{repo}/actions/runs/{run_id}")
    created = datetime.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00"))
    day = slot_for(created).date() if run["event"] == "schedule" else created.date()
    fleet = read_fleet("develop")
    heads = {r: request("GET", f"repos/{r}/branches/develop")["commit"]["sha"] for r in fleet["repos"]}
    base = baseline(daily_dir, map_path)
    changes = {}
    if base:
        for r, head in sorted(heads.items()):
            if r not in base["heads"]:
                changes[r] = [{"sha": head, "note": "new to the installer set"}]
            elif base["heads"][r] != head:
                changes[r] = changes_since(r, base["heads"][r], head)
    return {
        "date": day.isoformat(),
        "run": {"id": run["id"], "event": run["event"], "created_at": run["created_at"], "url": run["html_url"],
                "note": os.environ.get("NOTE") or None},
        "order": config["order"], "schedule_start": config.get("schedule_start"),
        "fleet": dict(fleet, installer_sha=fleet["installer"]["sha"]),
        "repos": [{"repo": r, "head": h} for r, h in sorted(heads.items())],
        "heads": heads, "baseline": base, "changes": changes,
        "lockstep": fetch_lockstep(fleet["repos"], datetime.datetime.now(datetime.timezone.utc)),
    }


def main(argv):
    if len(argv) == 4 and argv[1] == "--fleet":
        with open(argv[2], encoding="utf-8") as handle:
            fleet = json.load(handle)["fleet"]
        with open(argv[3], "w", encoding="utf-8") as handle:
            json.dump(fleet, handle, indent=1)
        return 0
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open("config/daily.json", encoding="utf-8") as handle:
        config = json.load(handle)
    plan = make_plan(config, "results/daily", "map/map.json")
    with open(argv[1], "w", encoding="utf-8") as handle:
        json.dump(plan, handle, indent=1)
    print(f"{plan['date']}: {len(plan['heads'])} repos, {sum(len(v) for v in plan['changes'].values())} changes "
          f"since {plan['baseline']['source'] if plan['baseline'] else 'nothing'}; lockstep {plan['lockstep']['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
