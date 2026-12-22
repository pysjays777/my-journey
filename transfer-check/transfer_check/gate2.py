"""Gate 2: after upload, compare what the platform actually holds with what was approved."""
from decimal import Decimal

from . import config


def _key(r):
    return tuple(str(r[c]) for c in config.KEY)


def compare_live(approved_rows, live_rows):
    approved = {_key(r): r for r in approved_rows}
    live = {_key(r): r for r in live_rows}
    findings = []
    for k, a in approved.items():
        if k not in live:
            findings.append(("missing_live", k, None))
            continue
        for col in ("promo_price", "promo_stock"):
            if Decimal(str(a[col])) != Decimal(str(live[k][col])):   # exact decimals, no rounding
                findings.append(("value_differs", k, f"{col}: approved {a[col]}, live {live[k][col]}"))
    for k in live.keys() - approved.keys():
        findings.append(("live_only", k, None))
    return findings
