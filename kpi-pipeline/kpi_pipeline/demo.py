import os
import tempfile
from datetime import datetime

from . import pipeline, sample


def run_demo():
    state = os.path.join(tempfile.mkdtemp(), "state.json")
    rows = sample.generate(datetime(2026, 11, 2), 28)
    records, q1 = pipeline.run(rows, state)
    _, q2 = pipeline.run(rows, state)         # same inbox again: nothing new should load
    return records, q1, q2


def main():
    records, q1, q2 = run_demo()
    print("first run :", q1)
    print("second run:", q2)
    daily = pipeline.daily_by_owner(records)
    print("days:", len(daily), "| still open:", pipeline.open_backlog(records))
    for d, v in list(daily.items())[:3]:
        print(" ", d, v)


if __name__ == "__main__":
    main()
