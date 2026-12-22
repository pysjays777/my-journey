"""Price risk: flag rows whose discount is large enough to cost real money if wrong."""
from decimal import Decimal, InvalidOperation

from . import config


def _d(v):
    try:
        d = Decimal(str(v))
        return d if d > 0 else None
    except (InvalidOperation, ValueError):
        return None


def score_row(values):
    """Return (severity, hits, incomplete_rules) for one row."""
    price, stock = _d(values.get("promo_price")), _d(values.get("promo_stock"))
    hits, incomplete = [], []
    for name, ref_col, min_pct, min_exposure, severity in config.RISK_RULES:
        ref = _d(values.get(ref_col))
        if price is None or stock is None or ref is None:
            incomplete.append(name)        # missing data is never treated as safe
            continue
        drop = max(ref - price, Decimal(0))
        pct = drop / ref * 100
        exposure = drop * stock
        if pct >= min_pct and exposure >= min_exposure:
            hits.append((name, severity, pct.quantize(Decimal("0.1")), exposure.quantize(Decimal("0.01"))))
    order = config.SEVERITY_ORDER
    top = max([h[1] for h in hits], key=order.index, default="none")
    return top, hits, incomplete


def score_batch(rows):
    results = [score_row(r) for r in rows]
    top = max([r[0] for r in results], key=config.SEVERITY_ORDER.index, default="none")
    return top, results
