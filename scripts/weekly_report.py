"""Weekly machine-data report over the daily records (pilot-plan sections 5.4 and 8).

usage: weekly_report.py <daily-dir> <start-date> <end-date> <out-dir> [<as-of>]

Reads every results/daily/*.json. Runs created in start <= date < end are the
week's data, every one of them, each marked scheduled or manual: builds,
blame, changes and series count both. Slots, lag and missed slots come from
scheduled runs only, derived by the queue model in schedule_health.py over all
records, so a manual run never clears a missed slot. <as-of> (ISO time,
default now) decides which slots are still pending. Writes weekly-<start>.json
and .md. The narrative stays local; this is machine data only.
"""

import collections
import datetime
import glob
import json
import os
import statistics
import sys

from audit_report import table
from daily_report import SLOT_COLUMNS, columns
from schedule_health import parse, slot_statuses


def kind(daily):
    return "scheduled" if daily["run"].get("event") == "schedule" else "manual"


def scheduled_runs(dailies):
    """Every scheduled run any record knows of: its own run, and the runs API list it read."""
    runs = {}
    for daily in dailies:
        for run in daily.get("health", {}).get("scheduled_runs", []):
            runs[run["id"]] = run["created_at"]
        if kind(daily) == "scheduled":
            runs[daily["run"]["id"]] = daily["run"]["created_at"]
    return [{"id": i, "created_at": c} for i, c in runs.items()]


def schedule_start(dailies):
    starts = {d.get("health", {}).get("schedule_start") for d in dailies} - {None}
    return min(starts) if starts else None


def aggregate(dailies, start, end, as_of, history=None):
    """dailies: the week's records. history: all records (for the schedule); defaults to dailies."""
    history = dailies if history is None else history
    runs = sorted(dailies, key=lambda d: d["run"]["created_at"])
    repo_runs = sum(sum(d["counts"].values()) for d in runs)
    failing = sum(len(d["failures"]) for d in runs)
    changes = sum(d["changes"]["count"] for d in runs)
    minutes = [d["build_minutes"] for d in runs]

    first = schedule_start(history)
    derived = slot_statuses(scheduled_runs(history), first, as_of) if first else {"runs": [], "slots": [], "early_runs": []}
    slots = [s for s in derived["slots"] if start <= s["slot"] < end]
    slot_of = {r["id"]: r for r in derived["runs"]}
    lags = [s["lag_hours"] for s in slots if "lag_hours" in s]

    publishes = [{"version": d["lockstep"]["version"], "published": d["lockstep"]["published"],
                  "first_run": d["run"]["id"], "run_created_at": d["run"]["created_at"], "run_kind": kind(d),
                  "hours_after_publish": d["lockstep"]["hours_after_publish"],
                  "covered_pass": sum(1 for s in d["lockstep"].get("covered_status", {}).values() if s == "pass"),
                  "covered": len(d["lockstep"].get("covered_status", {}))}
                 for d in runs if d.get("lockstep", {}).get("first_run_after_publish")]
    latest = runs[-1]["lockstep"] if runs else {}
    return {
        "from": start, "to": end, "as_of": as_of.isoformat(),
        "runs": [{"date": d["date"], "run": d["run"].get("id"), "kind": kind(d), "created_at": d["run"]["created_at"],
                  "slot": slot_of.get(d["run"]["id"], {}).get("slot"),
                  "lag_hours": slot_of.get(d["run"]["id"], {}).get("lag_hours"),
                  "note": d["run"].get("note")} for d in runs],
        "repo_runs": repo_runs,
        "failing_repo_runs": failing,
        "break_rate_per_repo_run": round(failing / repo_runs, 3) if repo_runs else None,
        "changes": changes,
        "failing_repo_runs_per_change": round(failing / changes, 3) if changes else None,
        "attribution": dict(collections.Counter(f["attribution"]["kind"] for d in runs for f in d["failures"])),
        "time_to_green_hours": [r["hours_to_green"] for d in runs for r in d["recovered"]],
        "still_failing": runs[-1]["streaks"] if runs else {},
        "drop_bounds": [{"date": d["date"], "run": d["run"]["id"], "repo": f["repo"], "drop_bound": f["drop_bound"]}
                        for d in runs for f in d["failures"]],
        "one_version_at_heads": [{"date": d["date"], "run": d["run"]["id"],
                                  **{k: (len(v) if isinstance(v, list) else v) for k, v in d["map_summary"].items()}}
                                 for d in runs],
        "series": {"changes": sum(d["series"]["changes"] for d in runs),
                   "commits_in_those_prs": sum(d["series"].get("commits_in_those_prs", 0) for d in runs),
                   "explicit_links": sum(d["series"]["explicit_links"] for d in runs),
                   "branch_groups": sum(len(d["series"]["branch_groups"]) for d in runs),
                   "bursts": sum(len(d["series"]["bursts"]) for d in runs),
                   "overlap": sum(d["series"]["overlap_links_in_same_branch_group"] for d in runs)},
        "lockstep": {"latest": {k: latest.get(k) for k in ("version", "published", "age_days")} if latest else {},
                     "first_run_after_each_publish": publishes},
        "fleet_changes": [{"date": d["date"], "run": d["run"]["id"], **d["fleet_change"]} for d in runs
                          if d["fleet_change"]["added"] or d["fleet_change"]["removed"]],
        "build_minutes": {"median": statistics.median(minutes) if minutes else None, "max": max(minutes) if minutes else None},
        "health": {"runs": len(runs), "scheduled": sum(1 for d in runs if kind(d) == "scheduled"),
                   "manual": sum(1 for d in runs if kind(d) == "manual"),
                   "schedule_start": first,
                   "lag_hours": {"median": statistics.median(lags) if lags else None, "max": max(lags) if lags else None},
                   "slots": slots,
                   "missed_slots": [s["slot"] for s in slots if s["status"] == "missed"],
                   "pending_slots": [{"slot": s["slot"], "missed_at": s["missed_at"]} for s in slots if s["status"] == "pending"],
                   "early_runs": derived["early_runs"]},
    }


def render_weekly(week):
    health = week["health"]
    out = [f"# Weekly fleet build report {week['from']} to {week['to']} (exclusive)", "",
           f"{health['runs']} runs ({health['scheduled']} scheduled, {health['manual']} manual), {week['repo_runs']} repo-runs, "
           f"{week['failing_repo_runs']} failing (rate {week['break_rate_per_repo_run']}); {week['changes']} merged changes "
           f"({week['failing_repo_runs_per_change']} failing repo-runs per change). No exclusions. "
           "Every run counts for builds and blame; slots and lag count scheduled runs only.", "",
           "## Attribution", "", table([week["attribution"]] if week["attribution"] else []),
           "## Time to green (hours)", "", ", ".join(str(h) for h in week["time_to_green_hours"]) or "None.", "",
           "Still failing at the end of the week:", "", table(week["still_failing"]),
           "## Drop-size bound", "", table(week["drop_bounds"]),
           "## One-version and undeclared at heads", "", table(week["one_version_at_heads"]),
           "## Series", "", table([week["series"]]),
           "## Lockstep baseline", "", table([week["lockstep"]["latest"]] if week["lockstep"]["latest"] else []),
           "First daily run after each publish:", "", table(week["lockstep"]["first_run_after_each_publish"]),
           "## Fleet list changes", "", table(week["fleet_changes"]),
           "## Build cost (minutes)", "", table([week["build_minutes"]]),
           "## Pilot health", "",
           f"Slots derived as of {week['as_of']} by the queue model from scheduled runs only.", "",
           table([{"runs": health["runs"], "scheduled": health["scheduled"], "manual": health["manual"],
                   "lag median h": health["lag_hours"]["median"], "lag max h": health["lag_hours"]["max"],
                   "missed slots": health["missed_slots"], "pending slots": health["pending_slots"]}]),
           "Slots:", "", table(columns(health["slots"], SLOT_COLUMNS)),
           "## Runs", "", table(week["runs"])]
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    if len(argv) not in (5, 6):
        print(__doc__, file=sys.stderr)
        return 2
    directory, start, end, out = argv[1:5]
    as_of = parse(argv[5]) if len(argv) == 6 else datetime.datetime.now(datetime.timezone.utc)
    history = []
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        with open(path, encoding="utf-8") as handle:
            history.append(json.load(handle))
    dailies = [d for d in history if start <= d["date"] < end]
    week = aggregate(dailies, start, end, as_of, history)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"weekly-{start}.json"), "w", encoding="utf-8") as handle:
        json.dump(week, handle, indent=1, sort_keys=True)
    with open(os.path.join(out, f"weekly-{start}.md"), "w", encoding="utf-8") as handle:
        handle.write(render_weekly(week))
    print(f"weekly-{start}: {week['health']['runs']} runs, missed {week['health']['missed_slots']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
