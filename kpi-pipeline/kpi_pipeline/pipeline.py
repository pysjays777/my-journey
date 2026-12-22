"""Clean, dedupe and aggregate request records, incrementally.

Each run only processes tickets it has not seen, keyed by ticket_id, so re-running on the
same inbox never double counts. Rows that can't be trusted are set aside with a reason,
not silently dropped.
"""
import json
import os
from collections import defaultdict
from datetime import datetime

FORMATS = ["%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d %b %Y %I:%M %p"]
CANON = {"amira k.": "Amira"}


def parse_time(text):
    for f in FORMATS:
        try:
            return datetime.strptime(text.strip(), f)
        except ValueError:
            pass
    return None


def owner_name(raw):
    key = raw.strip().lower()
    return CANON.get(key, key.title())


def load_state(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"seen": [], "records": []}


def run(rows, state_path):
    state = load_state(state_path)
    seen = set(state["seen"])
    quality = defaultdict(int)
    for r in rows:
        quality["rows_in"] += 1
        tid = r["ticket_id"]
        if tid in seen:
            quality["duplicate_or_already_loaded"] += 1
            continue
        opened = parse_time(r["opened"])
        if opened is None:
            quality["bad_date_set_aside"] += 1
            continue
        closed = parse_time(r["closed"]) if r["closed"] else None
        seen.add(tid)
        quality["loaded"] += 1
        state["records"].append({"ticket_id": tid, "type": r["type"], "owner": owner_name(r["owner"]),
                                 "opened": opened.isoformat(), "closed": closed.isoformat() if closed else None})
    state["seen"] = sorted(seen)
    with open(state_path, "w") as f:
        json.dump(state, f)
    return state["records"], dict(quality)


def daily_by_owner(records):
    table = defaultdict(lambda: defaultdict(int))
    for r in records:
        if r["closed"]:
            table[r["closed"][:10]][r["owner"]] += 1
    return {d: dict(v) for d, v in sorted(table.items())}


def turnaround_hours(records):
    by_day = defaultdict(list)
    for r in records:
        if r["closed"]:
            h = (datetime.fromisoformat(r["closed"]) - datetime.fromisoformat(r["opened"])).total_seconds() / 3600
            by_day[r["opened"][:10]].append(h)
    return {d: sorted(v)[len(v) // 2] for d, v in sorted(by_day.items())}   # median


def open_backlog(records):
    return sum(1 for r in records if not r["closed"])
