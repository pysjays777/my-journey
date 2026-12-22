from collections import Counter

from .pipeline import Triage
from .sample import day


def run_demo():
    events = day()
    tr = Triage()
    for t, conv, text in events:
        tr.receive(t, conv, text)
    tr.flush(10 ** 9)
    return events, tr


def main():
    events, tr = run_demo()
    print(f"{len(events)} messages -> {len(tr.calls)} analyses -> {len(tr.tickets)} tickets "
          f"({tr.skipped_small_talk} small-talk bursts closed with no analysis)")
    print("by category:", dict(Counter(t["category"] for t in tr.tickets)))
    print("urgent:", sum(t["urgency"] == "high" for t in tr.tickets))
    for t in tr.tickets[:4]:
        print(" ", t)


if __name__ == "__main__":
    main()
