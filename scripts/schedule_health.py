"""Daily schedule health: each run's lag behind its cron slot, and slots with no run.

The slot is 17 3 * * * (03:17 UTC). A run is assigned to the latest slot at or
before its created_at. Lags on this owner have been 18 to 23 h, so a run more
than 24 h late would be assigned to the next slot and show as a missed day plus
a short lag; the record keeps every created_at so that case can be re-read.
"""

import datetime

SLOT_HOUR, SLOT_MINUTE = 3, 17


def slot_for(created):
    slot = created.replace(hour=SLOT_HOUR, minute=SLOT_MINUTE, second=0, microsecond=0)
    return slot if slot <= created else slot - datetime.timedelta(days=1)


def lag_hours(created):
    return round((created - slot_for(created)).total_seconds() / 3600, 2)


def missed_slots(created_ats, start, end):
    """Slot dates in [start, end) with no scheduled run assigned to them."""
    covered = {slot_for(c).date() for c in created_ats}
    missed, day = [], start
    while day < end:
        if day not in covered:
            missed.append(day.isoformat())
        day += datetime.timedelta(days=1)
    return missed


def health(event, created_at, scheduled_runs, schedule_start, today):
    """Record for one run. scheduled_runs: [{id, created_at}] of this workflow's schedule runs."""
    created = datetime.datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    times = [datetime.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) for r in scheduled_runs]
    record = {"event": event, "created_at": created_at,
              "lag_hours": lag_hours(created) if event == "schedule" else None,
              "slot": slot_for(created).isoformat() if event == "schedule" else None,
              "schedule_start": schedule_start,
              "scheduled_runs": [{"id": r["id"], "created_at": r["created_at"],
                                  "slot": slot_for(t).date().isoformat(), "lag_hours": lag_hours(t)}
                                 for r, t in zip(scheduled_runs, times)],
              "missed_slots": []}
    if schedule_start:
        # A slot's run can still be pending for up to a day, so only slots
        # before yesterday's are counted as missed.
        start = datetime.date.fromisoformat(schedule_start)
        record["missed_slots"] = missed_slots(times, start, today - datetime.timedelta(days=1))
    return record
