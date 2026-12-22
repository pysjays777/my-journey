def ema(values, n):
    k, out = 2 / (n + 1), []
    for i, v in enumerate(values):
        out.append(v if i == 0 else v * k + out[-1] * (1 - k))
    return out


def rsi(closes, n=14):
    out, gain, loss = [None] * len(closes), 0.0, 0.0
    for i in range(1, len(closes)):
        ch = closes[i] - closes[i - 1]
        g, l = max(ch, 0), max(-ch, 0)
        if i <= n:
            gain += g / n
            loss += l / n
        else:
            gain = (gain * (n - 1) + g) / n
            loss = (loss * (n - 1) + l) / n
        if i >= n:
            out[i] = 100.0 if loss == 0 else 100 - 100 / (1 + gain / loss)
    return out


def atr(candles, n=14):
    out, prev = [], None
    for c in candles:
        tr = c["high"] - c["low"] if prev is None else max(c["high"] - c["low"], abs(c["high"] - prev), abs(c["low"] - prev))
        out.append(tr if not out else (out[-1] * (n - 1) + tr) / n)
        prev = c["close"]
    return out
