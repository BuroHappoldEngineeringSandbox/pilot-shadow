"""Week-0 timer measurement, from the Actions runs API rather than our own heartbeat.

usage: week0_timer.py <owner/repo> <start> <end> [<exclude-start> <exclude-end>]
       times in ISO 8601 UTC, e.g. 2026-12-01T00:00:00Z

Reports two delays per scheduled run, separately:
- schedule delay: created_at minus its cron time (scheduler latency). The pass bars apply to this.
- queue wait: run_started_at minus created_at (waiting for a runner or the concurrency group).

The cron time is the latest slot of '7,22,37,52 * * * *' at or before created_at, so a
schedule delay above 15 min is assigned to a later slot and under-reported; the fire count
and gaps expose that case.

With an exclusion window (the manual test block), the report is given twice: over the whole
period, and with the window removed (its slots, its runs, and no gap spanning it).
"""

import datetime
import json
import statistics
import sys

from github_api import request

SLOT_MINUTES = (7, 22, 37, 52)
WORKFLOW = "heartbeat.yml"
BARS = {"fires_pct": 90.0, "max_gap_min": 120.0, "schedule_delay_median_min": 15.0, "schedule_delay_p95_min": 60.0}


def parse(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


def slots(start, end):
    t = start.replace(minute=0, second=0, microsecond=0)
    while t < end:
        for minute in SLOT_MINUTES:
            slot = t.replace(minute=minute)
            if start <= slot < end:
                yield slot
        t += datetime.timedelta(hours=1)


def latest_slot(at):
    candidates = [at.replace(minute=m, second=0, microsecond=0) for m in SLOT_MINUTES]
    earlier = [c for c in candidates if c <= at]
    if earlier:
        return max(earlier)
    return at.replace(minute=SLOT_MINUTES[-1], second=0, microsecond=0) - datetime.timedelta(hours=1)


def scheduled_runs(repo, start, end):
    runs, page = [], 1
    while True:
        data = request("GET", f"repos/{repo}/actions/workflows/{WORKFLOW}/runs?event=schedule&per_page=100&page={page}")
        batch = data["workflow_runs"]
        runs.extend(r for r in batch if start <= parse(r["created_at"]) < end)
        if len(batch) < 100:
            return runs
        page += 1


def percentile(values, pct):
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, round(pct / 100 * len(ordered)) - 1))
    return ordered[index]


def minutes(delta):
    return delta.total_seconds() / 60


def measure(runs, segments):
    """segments: list of (start, end) periods measured; runs outside them are ignored."""
    def inside(at):
        return any(a <= at < b for a, b in segments)

    kept = [r for r in runs if inside(parse(r["created_at"]))]
    expected = sum(len(list(slots(a, b))) for a, b in segments)
    report = {"expected": expected, "fires": len(kept)}
    if not kept:
        report["pass"] = False
        return report

    schedule_delays = [minutes(parse(r["created_at"]) - latest_slot(parse(r["created_at"]))) for r in kept]
    queue_waits = [minutes(parse(r["run_started_at"]) - parse(r["created_at"])) for r in kept]

    gaps = []
    for a, b in segments:
        created = sorted(parse(r["created_at"]) for r in kept if a <= parse(r["created_at"]) < b)
        edges = [a] + created + [b]
        gaps.extend(minutes(y - x) for x, y in zip(edges, edges[1:]))

    report.update({
        "fires_pct": round(100 * len(kept) / expected, 1),
        "max_gap_min": round(max(gaps), 1),
        "gaps_over_30_min": sum(1 for g in gaps if g > 30),
        "schedule_delay_median_min": round(statistics.median(schedule_delays), 1),
        "schedule_delay_p95_min": round(percentile(schedule_delays, 95), 1),
        "queue_wait_median_min": round(statistics.median(queue_waits), 1),
        "queue_wait_p95_min": round(percentile(queue_waits, 95), 1),
        "cancelled": sum(1 for r in kept if r.get("conclusion") == "cancelled"),
    })
    report["pass"] = (
        report["fires_pct"] >= BARS["fires_pct"]
        and report["max_gap_min"] <= BARS["max_gap_min"]
        and report["schedule_delay_median_min"] <= BARS["schedule_delay_median_min"]
        and report["schedule_delay_p95_min"] <= BARS["schedule_delay_p95_min"]
    )
    return report


def main(argv):
    if len(argv) not in (4, 6):
        print(__doc__, file=sys.stderr)
        return 2
    repo, start, end = argv[1], parse(argv[2]), parse(argv[3])
    runs = scheduled_runs(repo, start, end)
    output = {"bars": BARS, "including_test_block": measure(runs, [(start, end)])}
    if len(argv) == 6:
        ex_start, ex_end = parse(argv[4]), parse(argv[5])
        output["test_block"] = {"start": argv[4], "end": argv[5]}
        output["excluding_test_block"] = measure(runs, [(start, ex_start), (ex_end, end)])
    print(json.dumps(output, indent=2))
    final = output.get("excluding_test_block", output["including_test_block"])
    return 0 if final["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
