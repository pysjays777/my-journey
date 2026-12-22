"""Draw docs/triage-day.png from the demo day. Needs matplotlib."""
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from triage.demo import run_demo


def main():
    events, tr = run_demo()
    hours = list(range(8, 24))
    msgs = Counter(t // 3600 for t, _, _ in events)
    calls = Counter(t // 3600 for t in tr.calls)
    tickets = Counter(t["t"] // 3600 for t in tr.tickets)

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.7, 1]})
    w = 0.28
    ax.bar([h - w for h in hours], [msgs[h] for h in hours], w, color="#94a3b8", label=f"messages ({len(events)})")
    ax.bar(hours, [calls[h] for h in hours], w, color="#2563eb", label=f"analyses run ({len(tr.calls)})")
    ax.bar([h + w for h in hours], [tickets[h] for h in hours], w, color="#16a34a", label=f"tickets opened ({len(tr.tickets)})")
    ax.set_xticks(hours, [f"{h}:00" for h in hours], rotation=60, fontsize=7)
    ax.set_title("One day of chat: bursts are analysed once, not per message")
    ax.legend(frameon=False, fontsize=8)

    cats = ["delivery", "wrong_item", "account", "payment"]
    high = Counter(t["category"] for t in tr.tickets if t["urgency"] == "high")
    normal = Counter(t["category"] for t in tr.tickets if t["urgency"] == "normal")
    bx.barh(cats, [normal[c] for c in cats], color="#93c5fd", label="normal")
    bx.barh(cats, [high[c] for c in cats], left=[normal[c] for c in cats], color="#dc2626", label="urgent")
    bx.invert_yaxis()
    bx.set_title("Tickets by problem and urgency")
    bx.legend(frameon=False, fontsize=8, loc="lower right")
    for a in (ax, bx):
        a.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Made-up chat traffic; keyword analyzer stands in for the model.", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("docs/triage-day.png", dpi=130)
    print("wrote docs/triage-day.png")


if __name__ == "__main__":
    main()
