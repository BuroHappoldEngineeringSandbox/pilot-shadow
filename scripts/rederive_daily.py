"""Re-derive fields of existing daily records from data they already hold, and rewrite .json and .md.

usage: rederive_daily.py <daily-dir> <record-name>...   (names without extension, e.g. 2026-12-05-47517906960)

Offline: no API calls. Re-derives
- series, from the record's own change items (links counted once per PR pair);
- health, reduced to raw created times (slots are derived at report time);
- lockstep, first daily run after the publish, against the previous record by created_at.
Build results, changes and attribution are not touched.
"""

import glob
import json
import os
import sys

from daily_report import render_daily
from lockstep import first_run_after_publish
from schedule_health import health as raw_health, parse
from series import summarise as series_summary


def rederive(daily, previous):
    daily = dict(daily)
    daily["series"] = series_summary(daily["changes"]["items"])
    health = daily.get("health", {})
    daily["health"] = raw_health(health.get("event", daily["run"].get("event")),
                                 health.get("created_at", daily["run"]["created_at"]),
                                 health.get("scheduled_runs", []), health.get("schedule_start"))
    lockstep = dict(daily.get("lockstep") or {})
    if lockstep:
        lockstep.pop("published_today", None)
        lockstep.update(first_run_after_publish(lockstep, previous["run"]["created_at"] if previous else None,
                                                daily["run"]["created_at"]))
        daily["lockstep"] = lockstep
    return daily


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    directory, names = argv[1], set(argv[2:])
    records = {}
    for path in glob.glob(os.path.join(directory, "*.json")):
        with open(path, encoding="utf-8") as handle:
            records[os.path.splitext(os.path.basename(path))[0]] = json.load(handle)
    missing = names - set(records)
    if missing:
        print(f"not found: {sorted(missing)}", file=sys.stderr)
        return 1
    ordered = sorted(records, key=lambda n: parse(records[n]["run"]["created_at"]))
    for index, name in enumerate(ordered):
        if name not in names:
            continue
        previous = records[ordered[index - 1]] if index else None
        daily = rederive(records[name], previous)
        with open(os.path.join(directory, name + ".json"), "w", encoding="utf-8", newline="\n") as handle:
            json.dump(daily, handle, indent=1, sort_keys=True)
        with open(os.path.join(directory, name + ".md"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(render_daily(daily))
        print(name, "links", daily["series"]["explicit_links"],
              "first after publish", daily["lockstep"].get("first_run_after_publish"),
              daily["lockstep"].get("hours_after_publish"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
