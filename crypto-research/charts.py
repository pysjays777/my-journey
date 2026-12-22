"""Draw docs/research-terminal.png from the demo run. Needs matplotlib."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from research import engine
from research.candles import synthetic


def main():
    candles = synthetic()
    res = engine.run(candles)
    x = [c["t"] / 24 for c in candles]
    closes = [c["close"] for c in candles]
    fig, (ax, rx, ex) = plt.subplots(3, 1, figsize=(11, 7.2), sharex=True, gridspec_kw={"height_ratios": [3, 1, 1.3]})
    ax.plot(x, closes, color="#334155", lw=0.8, label="price")
    ax.plot(x, res["ema_fast"], color="#2563eb", lw=1, label="EMA 20")
    ax.plot(x, res["ema_slow"], color="#f59e0b", lw=1, label="EMA 100")
    for t in res["trades"]:
        ax.scatter(t["entry_t"] / 24, t["entry"], marker="^", color="#16a34a", s=36, zorder=3)
        ax.scatter(t["exit_t"] / 24, t["exit"], marker="v", color="#16a34a" if t["pnl"] > 0 else "#dc2626", s=36, zorder=3)
    for b in res["blocked"]:
        ax.scatter(b["t"] / 24, closes[b["t"]], marker="x", color="#9333ea", s=36, zorder=3)
    ax.scatter([], [], marker="^", color="#16a34a", label="paper entry")
    ax.scatter([], [], marker="v", color="#dc2626", label="exit (red = loss)")
    ax.scatter([], [], marker="x", color="#9333ea", label="setup blocked by risk gate")
    ax.set_title("Made-up BTC-like price: signals, risk gate and paper trades")
    ax.legend(frameon=False, fontsize=7, ncol=2, loc="lower left")
    rx.plot(x, [v if v is not None else float("nan") for v in res["rsi"]], color="#0f766e", lw=0.6)
    rx.axhline(45, color="#94a3b8", ls="--", lw=0.8)
    rx.set_ylabel("RSI 14")
    ex.plot([i / 24 for i, _ in res["equity"]], [e for _, e in res["equity"]], color="#2563eb")
    ex.axhline(10000, color="#94a3b8", ls="--", lw=0.8)
    ex.set_ylabel("Paper equity")
    ex.set_xlabel("Day")
    for a in (ax, rx, ex):
        a.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.005, "Synthetic candles. Research only: no real orders. Each trade risks at most 1% of equity.", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig("docs/research-terminal.png", dpi=130)
    print("wrote docs/research-terminal.png")


if __name__ == "__main__":
    main()
