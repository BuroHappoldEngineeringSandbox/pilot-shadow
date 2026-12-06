"""Daily schedule health, derived at report time from raw run created times (pilot-plan section 5.4).

Records store only each scheduled run's id and created_at; slots are derived
here, so the rule can change without losing data.

The rule is the queue model from the schedule investigation. The cron slot is
17 3 * * * (03:17 UTC). The workflow waits on one slot at a time, starting with
the first slot at or after schedule_start. A scheduled run fills the slot being
waited on, whatever its lag. The next slot waited on is the first one after
that run's created_at, so any slot in between is skipped and counts as missed.
A slot with no run is pending until 36 h after it, then missed. A run more than
36 h late still fills its slot for lag, but the slot counts as missed (the
missed-day rule). Manual runs never fill a slot.
"""

import datetime

SLOT_HOUR, SLOT_MINUTE = 3, 17
MISSED_AFTER = datetime.timedelta(hours=36)
DAY = datetime.timedelta(days=1)


def parse(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


def first_slot_at_or_after(moment):
    slot = moment.replace(hour=SLOT_HOUR, minute=SLOT_MINUTE, second=0, microsecond=0)
    return slot if slot >= moment else slot + DAY


def first_slot_after(moment):
    slot = first_slot_at_or_after(moment)
    return slot if slot > moment else slot + DAY


def hours(delta):
    return round(delta.total_seconds() / 3600, 2)


def slot_statuses(scheduled_runs, schedule_start, as_of):
    """scheduled_runs: [{id, created_at}]; schedule_start: 'YYYY-MM-DD'; as_of: aware datetime.

    Returns runs with their slot and lag, every slot from schedule_start to
    as_of with its status, and runs that came before the slot being waited on.
    """
    start = datetime.datetime.fromisoformat(schedule_start).replace(tzinfo=datetime.timezone.utc)
    waiting = first_slot_at_or_after(start)
    filled, runs, early = {}, [], []
    for run in sorted(scheduled_runs, key=lambda r: parse(r["created_at"])):
        created = parse(run["created_at"])
        if created < waiting:
            early.append({"id": run["id"], "created_at": run["created_at"]})
            continue
        filled[waiting] = run
        runs.append({"id": run["id"], "created_at": run["created_at"], "slot": waiting.date().isoformat(),
                     "lag_hours": hours(created - waiting)})
        waiting = first_slot_after(created)
    slots, slot = [], first_slot_at_or_after(start)
    while slot <= as_of:
        entry = {"slot": slot.date().isoformat()}
        run = filled.get(slot)
        if run:
            lag = parse(run["created_at"]) - slot
            entry.update(status="missed" if lag > MISSED_AFTER else "arrived", run=run["id"], lag_hours=hours(lag))
        elif slot < waiting:
            entry.update(status="missed")
        elif as_of < slot + MISSED_AFTER:
            entry.update(status="pending", missed_at=(slot + MISSED_AFTER).isoformat())
        else:
            entry.update(status="missed")
        slots.append(entry)
        slot += DAY
    return {"runs": runs, "slots": slots, "early_runs": early}


def health(event, created_at, scheduled_runs, schedule_start):
    """Raw record for one run: no slot or lag, those are derived at report time."""
    return {"event": event, "created_at": created_at, "schedule_start": schedule_start,
            "scheduled_runs": [{"id": r["id"], "created_at": r["created_at"]} for r in scheduled_runs]}
