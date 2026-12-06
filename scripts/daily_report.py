"""Turn one daily build into results/daily/<date>-<run>.json and .md (pilot-plan section 5.1).

usage: daily_report.py <daily-plan.json> <results.json> <daily-dir> <out-dir>

Runs in the publish job on validated data; executes no BHoM code. Needs
GH_TOKEN with actions: read and REPO, to read this workflow's scheduled runs.
<daily-dir> holds earlier daily records: the latest is the previous run.
"""

import glob
import json
import os
import sys

from audit_report import table
from build_audit import group_steps, overwritten_files
from oracle import attribute, carry_streaks, dependants, error_location
from lockstep import first_run_after_publish
from schedule_health import health as schedule_record, parse, slot_statuses
from series import summarise as series_summary

WORKFLOW = "daily.yml"


def short(repo):
    return repo.split("/", 1)[1]


def graph_of(fleet_map):
    graph = {}
    for edge in fleet_map.get("edges", []):
        graph.setdefault(short(edge["from"]), set()).add(short(edge["to"]))
        graph.setdefault(short(edge["to"]), set())
    return graph


def build_daily(plan, results, previous, health):
    from fleet_map import closure
    modules = group_steps(results)
    names = [m["module"] for m in modules]
    graph = graph_of(results.get("map", {}))
    for name in names:
        graph.setdefault(name, set())
    baseline = plan.get("baseline")
    changed = set()
    if baseline:
        changed = {short(r) for r, head in plan["heads"].items() if baseline["heads"].get(r) != head}
    started = results["started_at"]
    statuses = {m["module"]: m["status"] for m in modules}
    streaks, recovered = carry_streaks((previous or {}).get("streaks", {}), statuses, started)

    failures = []
    for m in modules:
        if m["status"] == "pass":
            continue
        error = m.get("first_error") or {}
        error_repo = error_location(error.get("error"), names)
        upstream = closure(graph, m["module"])
        failures.append({
            "repo": m["module"], "status": m["status"], "config": error.get("config"), "stage": error.get("stage"),
            "first_error": error.get("error") or m.get("reason"), "error_repo": error_repo,
            "attribution": attribute(m["module"], error_repo, changed, upstream, baseline is not None),
            "upstream_failing": sorted(u for u in upstream if statuses.get(u) not in (None, "pass")),
            "drop_bound": 1 + len(dependants(graph, m["module"])),
            "failing_since": streaks.get(m["module"]),
        })

    change_list = [dict(c, repo=r) for r, items in sorted(plan.get("changes", {}).items()) for c in items]
    counts = {"pass": 0, "fail": 0, "not_attempted": 0}
    for status in statuses.values():
        counts[status] = counts.get(status, 0) + 1
    checks = results.get("map", {}).get("checks", {})
    previous_repos = set((previous or {}).get("fleet", {}).get("repos", []))
    lockstep = dict(plan.get("lockstep") or {})
    if lockstep:
        lockstep.pop("published_today", None)
        lockstep.update(first_run_after_publish(lockstep, ((previous or {}).get("run") or {}).get("created_at"),
                                                plan["run"]["created_at"]))
        lockstep["covered_status"] = {short(r): statuses.get(short(r), "not built")
                                      for r in lockstep.get("fleet_repos_covered", [])}
    minutes = {m["module"]: round(sum(c["restore"]["seconds"] + c["build"]["seconds"] for c in m["configs"]) / 60, 2)
               for m in modules}
    return {
        "date": plan["date"], "run": plan["run"], "order": results.get("order"),
        "installer_sha": plan["fleet"].get("installer_sha"),
        "started_at": started, "finished_at": results.get("finished_at"), "runner": results.get("runner"),
        "fleet": {"repos": plan["fleet"]["repos"]},
        "fleet_change": {"added": sorted(set(plan["fleet"]["repos"]) - previous_repos) if previous else [],
                         "removed": sorted(previous_repos - set(plan["fleet"]["repos"]))},
        "heads": plan["heads"],
        "baseline": {"source": baseline["source"]} if baseline else None,
        "counts": counts,
        "repos": [{"repo": m["module"], "status": m["status"], "minutes": minutes[m["module"]],
                   "configs": [c["config"] for c in m["configs"]]} for m in modules],
        "failures": failures, "recovered": recovered, "streaks": streaks,
        "changes": {"count": len({(c["repo"], c["pr"]) for c in change_list if c.get("pr") is not None})
                             + sum(1 for c in change_list if c.get("pr") is None and c.get("sha") and not c.get("note")),
                    "commits": sum(1 for c in change_list if not c.get("note")),
                    "repos_changed": sorted(changed),
                    "items": [{k: c.get(k) for k in ("repo", "sha", "date", "pr", "title", "head_ref", "depends_on", "note")}
                              for c in change_list]},
        "series": series_summary(change_list),
        "map_summary": {"one_version_packages": len(checks.get("one_version_packages", [])),
                        "one_version_committed_dlls": len(checks.get("one_version_committed_dlls", [])),
                        "undeclared_build_order_risk": [f"{short(e['from'])} -> {short(e['to'])}"
                                                        for e in checks.get("undeclared_build_order_risk", [])],
                        "overwritten_files": [o["programdata path"] for o in overwritten_files(results)]
                        if results.get("modules") and "programdata_final" in results else []},
        "lockstep": lockstep,
        "build_minutes": round(sum(minutes.values()), 1),
        "health": health,
    }


def derived_health(daily):
    """Slot status as derived when the page is written; the weekly report derives it again."""
    health = daily["health"]
    if not health.get("schedule_start") or not daily.get("finished_at"):
        return {"runs": [], "slots": []}
    runs = list(health.get("scheduled_runs", []))
    if health.get("event") == "schedule" and all(r["id"] != daily["run"].get("id") for r in runs):
        runs.append({"id": daily["run"]["id"], "created_at": health["created_at"]})
    return slot_statuses(runs, health["schedule_start"], parse(daily["finished_at"]))


ITEM_COLUMNS = ("repo", "sha", "date", "pr", "title", "head_ref", "depends_on", "note")
SLOT_COLUMNS = ("slot", "status", "run", "lag_hours", "missed_at")


def columns(rows, keys):
    """Fix column order: records are stored with sorted keys, so a re-render must not depend on dict order."""
    return [dict({k: r.get(k) for k in keys}, **{k: v for k, v in r.items() if k not in keys}) for r in rows]


def render_daily(daily):
    counts = daily["counts"]
    run = daily["run"]
    health = daily["health"]
    derived = derived_health(daily)
    own = next((r for r in derived["runs"] if r["id"] == run.get("id")), {})
    out = [f"# Daily fleet build {daily['date']}", "",
           f"Run {run.get('url')} ({run.get('event')}), {daily['started_at']} to {daily['finished_at']}, "
           f"{daily.get('order')} order, installer list at `{(daily.get('installer_sha') or '')[:7]}`. "
           f"{counts['pass']} pass, {counts['fail']} fail, {counts['not_attempted']} not attempted. "
           f"Restore and build {daily['build_minutes']} min."
           + (f" Note: {run['note']}." if run.get("note") else ""),
           "", "Baseline for changes and attribution: " + (daily["baseline"]["source"] if daily["baseline"] else "none (first run)") + ".",
           "", "## Failures", "",
           table([{"repo": f["repo"], "config": f["config"], "first error": f["first_error"],
                   "attribution": f"{f['attribution']['kind']}: {', '.join(f['attribution']['repos'])}".rstrip(": "),
                   "failing since": f["failing_since"], "drop bound": f["drop_bound"]} for f in daily["failures"]]),
           "## Back to green", "", table(columns(daily["recovered"], ("repo", "failing_since", "green_at", "hours_to_green"))),
           "## Changes since the baseline", "",
           f"{daily['changes']['count']} merged changes ({daily['changes']['commits']} commits) in "
           f"{len(daily['changes']['repos_changed'])} repos. A merged change is a pull request, or a direct commit with none.", "",
           table(columns(daily["changes"]["items"], ITEM_COLUMNS)),
           "## Series", "",
           table(columns([{k: v for k, v in daily["series"].items() if not isinstance(v, list)}],
                         ("changes", "with_pr", "explicit_links", "explicit_links_both_in_window",
                          "overlap_links_in_same_branch_group"))),
           "Explicit links:", "", table(columns(daily["series"]["links"], ("from", "to", "target_in_window"))),
           "Branch-name groups:", "", table(columns(daily["series"]["branch_groups"], ("branch", "members"))),
           "Bursts (more than 10 changes on one branch name):", "", table(columns(daily["series"]["bursts"], ("branch", "changes"))),
           "## One-version and undeclared dependencies at heads", "", table(columns([daily["map_summary"]], ("one_version_packages", "one_version_committed_dlls",
                                                         "undeclared_build_order_risk", "overwritten_files"))),
           "## Lockstep baseline", "", table(columns([{k: v for k, v in daily["lockstep"].items() if k != "packages"}],
                         ("version", "published", "age_days", "first_run_after_publish", "hours_after_publish",
                          "fleet_repos_covered", "outside_fleet", "covered_status"))),
           "## Fleet list", "", table(columns([daily["fleet_change"]], ("added", "removed"))),
           "## Pilot health", "",
           "Slots are derived from raw created times by the queue model (scripts/schedule_health.py), "
           "as of this run's finish. A manual run never fills a slot.", "",
           table([{"event": health.get("event"), "created_at": health.get("created_at"), "slot": own.get("slot"),
                   "lag hours": own.get("lag_hours"), "schedule start": health.get("schedule_start")}]),
           "Slots:", "", table(columns(derived["slots"], SLOT_COLUMNS)),
           "## Per-repo results", "", table(columns(daily["repos"], ("repo", "status", "minutes", "configs")))]
    return "\n".join(out).rstrip() + "\n"


def latest_daily(directory):
    files = sorted(glob.glob(os.path.join(directory, "*.json")))
    if not files:
        return None
    with open(files[-1], encoding="utf-8") as handle:
        return json.load(handle)


def scheduled_runs():
    from github_api import request
    runs = request("GET", f"repos/{os.environ['REPO']}/actions/workflows/{WORKFLOW}/runs?event=schedule&per_page=100")
    return [{"id": r["id"], "created_at": r["created_at"]} for r in reversed(runs["workflow_runs"])]


def main(argv):
    if len(argv) != 5:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as handle:
        plan = json.load(handle)
    with open(argv[2], encoding="utf-8") as handle:
        results = json.load(handle)
    previous = latest_daily(argv[3])
    health = schedule_record(plan["run"]["event"], plan["run"]["created_at"], scheduled_runs(),
                             plan.get("schedule_start"))
    daily = build_daily(plan, results, previous, health)
    os.makedirs(argv[4], exist_ok=True)
    name = f"{plan['date']}-{plan['run']['id']}"
    with open(os.path.join(argv[4], name + ".json"), "w", encoding="utf-8") as handle:
        json.dump(daily, handle, indent=1, sort_keys=True)
    with open(os.path.join(argv[4], name + ".md"), "w", encoding="utf-8") as handle:
        handle.write(render_daily(daily))
    print(name, json.dumps(daily["counts"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
