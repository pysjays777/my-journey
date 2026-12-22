"""Draw docs/price-risk.png from a made-up batch of 400 promotion rows. Needs matplotlib."""
import random
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from transfer_check import config, risk

COLORS = {"none": "#9aa5b1", "watch": "#3b82f6", "review": "#f59e0b", "hold": "#dc2626"}


def make_batch(n=400, seed=7):
    rnd = random.Random(seed)
    rows = []
    for _ in range(n):
        ref = round(rnd.uniform(5, 400), 2)
        cut = min(max(rnd.betavariate(2, 6) + (0.45 if rnd.random() < 0.04 else 0), 0), 0.9)
        rows.append({"ref_price": ref, "avg_30d_price": round(ref * rnd.uniform(0.9, 1.05), 2),
                     "promo_price": round(ref * (1 - cut), 2), "promo_stock": rnd.choice([5, 10, 20, 50, 100, 200, 500])})
    return rows


def main():
    rows = make_batch()
    pts = []
    for r in rows:
        sev, _, _ = risk.score_row(r)
        drop = max(r["ref_price"] - r["promo_price"], 0)
        pts.append((drop / r["ref_price"] * 100, max(drop * r["promo_stock"], 1), sev))

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [2.3, 1]})
    for sev in config.SEVERITY_ORDER:
        xs = [p[0] for p in pts if p[2] == sev]
        ys = [p[1] for p in pts if p[2] == sev]
        ax.scatter(xs, ys, s=16, alpha=0.75, color=COLORS[sev], label=f"{sev} ({len(xs)})")
    for name, col, pct, exp, sev in config.RISK_RULES:
        if col == "ref_price":
            ax.axvline(float(pct), color=COLORS[sev], lw=0.8, ls="--")
            ax.axhline(float(exp), color=COLORS[sev], lw=0.8, ls="--")
    ax.set_yscale("log")
    ax.set_xlabel("Discount below reference price (%)")
    ax.set_ylabel("Money at risk if wrong (RM, log scale)")
    ax.set_title("Each promo row: depth of cut vs money at risk")
    ax.legend(loc="lower right", fontsize=8, frameon=False)

    counts = Counter(p[2] for p in pts)
    order = config.SEVERITY_ORDER
    bx.bar(order, [counts[s] for s in order], color=[COLORS[s] for s in order])
    for i, s in enumerate(order):
        bx.text(i, counts[s], str(counts[s]), ha="center", va="bottom", fontsize=9)
    bx.set_title("Outcome for 400 rows")
    bx.spines[["top", "right"]].set_visible(False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Made-up data and thresholds. Dashed lines are the demo's rule thresholds.", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("docs/price-risk.png", dpi=130)
    print("wrote docs/price-risk.png", dict(counts))


if __name__ == "__main__":
    main()
