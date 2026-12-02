"""Weekly machine-data report over the daily records (pilot-plan sections 5.4 and 8).

usage: weekly_report.py <daily-dir> <start-date> <end-date> <out-dir>

Reads results/daily/*.json with start <= date < end, keeping the last run of
each day, and writes weekly-<start>.json and .md. The narrative stays local;
this is machine data only.
"""

import collections
import glob
import json
import os
import statistics
import sys

from audit_report import table


def one_per_day(dailies):
    by_day = {}
    for daily in sorted(dailies, key=lambda d: (d["date"], d.get("started_at") or "")):
        by_day[daily["date"]] = daily
    return [by_day[d] for d in sorted(by_day)]


def aggregate(dailies):
    days = one_per_day(dailies)
    repo_days = sum(sum(d["counts"].values()) for d in days)
    failing = sum(len(d["failures"]) for d in days)
    changes = sum(d["changes"]["count"] for d in days)
    lags = [d["health"]["lag_hours"] for d in days if d["health"].get("lag_hours") is not None]
    missed = sorted({m for d in days for m in d["health"].get("missed_slots", [])})
    minutes = [d["build_minutes"] for d in days]
    return {
        "from": days[0]["date"] if days else None, "to": days[-1]["date"] if days else None,
        "days": len(days),
        "runs": [{"date": d["date"], "run": d["run"].get("id"), "event": d["run"].get("event"),
                  "note": d["run"].get("note")} for d in days],
        "repo_days": repo_days,
        "failing_repo_days": failing,
        "break_rate_per_repo_day": round(failing / repo_days, 3) if repo_days else None,
        "changes": changes,
        "failing_repo_days_per_change": round(failing / changes, 3) if changes else None,
        "attribution": dict(collections.Counter(f["attribution"]["kind"] for d in days for f in d["failures"])),
        "time_to_green_hours": [r["hours_to_green"] for d in days for r in d["recovered"]],
        "still_failing": days[-1]["streaks"] if days else {},
        "drop_bounds": [{"date": d["date"], "repo": f["repo"], "drop_bound": f["drop_bound"]} for d in days for f in d["failures"]],
        "one_version_at_heads": [{"date": d["date"], **{k: (len(v) if isinstance(v, list) else v)
                                                        for k, v in d["map_summary"].items()}} for d in days],
        "series": {"changes": sum(d["series"]["changes"] for d in days),
                   "explicit_links": sum(d["series"]["explicit_links"] for d in days),
                   "branch_groups": sum(len(d["series"]["branch_groups"]) for d in days),
                   "bursts": sum(len(d["series"]["bursts"]) for d in days),
                   "overlap": sum(d["series"]["overlap_links_in_same_branch_group"] for d in days)},
        "lockstep": {k: v for k, v in (days[-1]["lockstep"] if days else {}).items() if k != "packages"},
        "fleet_changes": [{"date": d["date"], **d["fleet_change"]} for d in days
                          if d["fleet_change"]["added"] or d["fleet_change"]["removed"]],
        "build_minutes": {"median": statistics.median(minutes) if minutes else None, "max": max(minutes) if minutes else None},
        "health": {"runs": len(days), "scheduled": sum(1 for d in days if d["health"].get("event") == "schedule"),
                   "lag_hours": {"median": statistics.median(lags) if lags else None, "max": max(lags) if lags else None},
                   "missed_slots": missed},
    }


def render_weekly(week):
    out = [f"# Weekly fleet build report {week['from']} to {week['to']}", "",
           f"{week['days']} days, {week['repo_days']} repo-days, {week['failing_repo_days']} failing "
           f"(rate {week['break_rate_per_repo_day']}); {week['changes']} merged changes "
           f"({week['failing_repo_days_per_change']} failing repo-days per change). No exclusions.", "",
           "## Attribution", "", table([week["attribution"]] if week["attribution"] else []),
           "## Time to green (hours)", "", ", ".join(str(h) for h in week["time_to_green_hours"]) or "None.", "",
           "Still failing at the end of the week:", "", table(week["still_failing"]),
           "## Drop-size bound", "", table(week["drop_bounds"]),
           "## One-version and undeclared at heads", "", table(week["one_version_at_heads"]),
           "## Series", "", table([week["series"]]),
           "## Lockstep baseline", "", table([week["lockstep"]] if week["lockstep"] else []),
           "## Fleet list changes", "", table(week["fleet_changes"]),
           "## Build cost (minutes)", "", table([week["build_minutes"]]),
           "## Pilot health", "", table([{"runs": week["health"]["runs"], "scheduled": week["health"]["scheduled"],
                                          "lag median h": week["health"]["lag_hours"]["median"],
                                          "lag max h": week["health"]["lag_hours"]["max"],
                                          "missed slots": week["health"]["missed_slots"]}]),
           "## Runs", "", table(week["runs"])]
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    if len(argv) != 5:
        print(__doc__, file=sys.stderr)
        return 2
    directory, start, end, out = argv[1:5]
    dailies = []
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        with open(path, encoding="utf-8") as handle:
            daily = json.load(handle)
        if start <= daily["date"] < end:
            dailies.append(daily)
    week = aggregate(dailies)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"weekly-{start}.json"), "w", encoding="utf-8") as handle:
        json.dump(week, handle, indent=1, sort_keys=True)
    with open(os.path.join(out, f"weekly-{start}.md"), "w", encoding="utf-8") as handle:
        handle.write(render_weekly(week))
    print(f"weekly-{start}: {week['days']} days")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
