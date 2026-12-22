"""Signal -> risk gate -> paper trade. Nothing here can place a real order.

Regime: trend is up when EMA20 > EMA100 on hourly closes.
Setup:  in an up trend, RSI dips under 45 then closes back above it (a pullback that turned).
Risk gate (all must pass before a paper trade opens):
  - risk per trade is RISK_PCT of equity, stop at STOP_ATR x ATR below entry
  - no new trade after DAILY_LOSS_PCT is lost in one day
  - COOLDOWN hours after any exit
Exit: stop loss, or take profit at TP_R x the risk, or trend flips down.
"""
from .indicators import atr, ema, rsi

RISK_PCT = 0.01
STOP_ATR = 2.0
TP_R = 2.0
DAILY_LOSS_PCT = 0.02
COOLDOWN = 6


def run(candles, equity=10000.0):
    closes = [c["close"] for c in candles]
    e50, e200, r, a = ema(closes, 20), ema(closes, 100), rsi(closes), atr(candles)
    trades, blocked, curve = [], [], []
    pos, last_exit, day_pnl = None, -10 ** 9, {}
    for i in range(101, len(candles)):
        c, day = candles[i], i // 24
        if pos:
            exit_px, why = None, None
            if c["low"] <= pos["stop"]:
                exit_px, why = pos["stop"], "stop"
            elif c["high"] >= pos["target"]:
                exit_px, why = pos["target"], "target"
            elif e50[i] < e200[i]:
                exit_px, why = c["close"], "trend flip"
            if exit_px:
                pnl = (exit_px - pos["entry"]) * pos["qty"]
                equity += pnl
                day_pnl[day] = day_pnl.get(day, 0) + pnl
                trades.append({**pos, "exit_t": i, "exit": exit_px, "why": why, "pnl": pnl})
                pos, last_exit = None, i
        elif e50[i] > e200[i] and r[i - 1] is not None and r[i - 1] < 45 <= r[i]:
            reason = None
            if i - last_exit < COOLDOWN:
                reason = "cooldown"
            elif day_pnl.get(day, 0) <= -DAILY_LOSS_PCT * equity:
                reason = "daily loss limit"
            if reason:
                blocked.append({"t": i, "why": reason})
            else:
                stop = c["close"] - STOP_ATR * a[i]
                qty = RISK_PCT * equity / (c["close"] - stop)
                pos = {"entry_t": i, "entry": c["close"], "stop": stop,
                       "target": c["close"] + TP_R * (c["close"] - stop), "qty": qty}
        curve.append((i, equity))
    return {"trades": trades, "blocked": blocked, "equity": curve, "ema_fast": e50, "ema_slow": e200, "rsi": r}
