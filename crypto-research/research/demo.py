from .candles import synthetic
from .engine import run


def main():
    candles = synthetic()
    res = run(candles)
    t = res["trades"]
    wins = [x for x in t if x["pnl"] > 0]
    print(f"{len(t)} paper trades, {len(wins)} winners, {len(res['blocked'])} setups blocked by the risk gate")
    print(f"equity 10000.00 -> {res['equity'][-1][1]:.2f}")
    worst = min(t, key=lambda x: x["pnl"]) if t else None
    if worst:
        print(f"worst trade lost {-worst['pnl']:.2f} (risk cap is 1% of equity per trade)")


if __name__ == "__main__":
    main()
