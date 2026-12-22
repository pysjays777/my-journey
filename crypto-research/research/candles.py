"""Made-up hourly candles with trending and choppy stretches. No exchange is called."""
import math
import random


def synthetic(hours=24 * 90, start=60000.0, seed=24):
    rnd = random.Random(seed)
    price, out, drift = start, [], 0.0
    for h in range(hours):
        if h % (24 * 12) == 0:
            drift = rnd.choice([0.0006, -0.0005, 0.0, 0.0])
        ret = drift + rnd.gauss(0, 0.006)
        o = price
        c = o * math.exp(ret)
        hi = max(o, c) * (1 + abs(rnd.gauss(0, 0.002)))
        lo = min(o, c) * (1 - abs(rnd.gauss(0, 0.002)))
        out.append({"t": h, "open": o, "high": hi, "low": lo, "close": c})
        price = c
    return out
