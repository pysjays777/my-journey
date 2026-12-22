"""Draw docs/kpi-dashboard.png from the demo run. Needs matplotlib."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from kpi_pipeline import pipeline
from kpi_pipeline.demo import run_demo

COLORS = {"Amira": "#2563eb", "Ben": "#16a34a", "Chloe": "#f59e0b", "Dev": "#9333ea"}


def main():
    records, q1, q2 = run_demo()
    daily = pipeline.daily_by_owner(records)
    days = list(daily)
    labels = [d[5:] for d in days]

    fig = plt.figure(figsize=(11, 6.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1])
    ax = fig.add_subplot(gs[0, :])
    bottom = [0] * len(days)
    for owner, c in COLORS.items():
        vals = [daily[d].get(owner, 0) for d in days]
        ax.bar(labels, vals, bottom=bottom, color=c, label=owner)
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_title("Requests completed per day, by owner")
    ax.legend(ncol=4, frameon=False, loc="upper left", fontsize=8)
    ax.tick_params(axis="x", labelrotation=60, labelsize=7)

    tat = pipeline.turnaround_hours(records)
    bx = fig.add_subplot(gs[1, 0])
    bx.plot([d[5:] for d in tat], list(tat.values()), marker="o", ms=3, color="#0f766e")
    bx.set_title("Median hours from request to done")
    bx.tick_params(axis="x", labelrotation=60, labelsize=7)
    bx.set_ylim(bottom=0)

    cx = fig.add_subplot(gs[1, 1])
    keys = ["loaded", "duplicate_or_already_loaded", "bad_date_set_aside"]
    names = ["loaded", "duplicate / already\nloaded", "bad date,\nset aside"]
    w = 0.38
    cx.bar([i - w / 2 for i in range(3)], [q1.get(k, 0) for k in keys], w, label="first run", color="#2563eb")
    cx.bar([i + w / 2 for i in range(3)], [q2.get(k, 0) for k in keys], w, label="re-run, same inbox", color="#94a3b8")
    for i, k in enumerate(keys):
        cx.text(i - w / 2, q1.get(k, 0), str(q1.get(k, 0)), ha="center", va="bottom", fontsize=8)
        cx.text(i + w / 2, q2.get(k, 0), str(q2.get(k, 0)), ha="center", va="bottom", fontsize=8)
    cx.set_xticks(range(3), names, fontsize=8)
    cx.set_title("Data quality: re-running adds nothing")
    cx.legend(frameon=False, fontsize=8)
    for a in (ax, bx, cx):
        a.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.005, "Made-up request data, 4 weeks.", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig("docs/kpi-dashboard.png", dpi=130)
    print("wrote docs/kpi-dashboard.png")


if __name__ == "__main__":
    main()
