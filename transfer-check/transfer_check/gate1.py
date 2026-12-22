"""Gate 1: build the upload CSV, then read it back and prove it matches the sheet."""
import csv
import io
from decimal import Decimal, InvalidOperation

from . import config


def select_rows(tab, row_numbers):
    """Decide which selected rows go out, and count every row held back."""
    out, skipped = [], {"hidden": 0, "not_ready": 0, "duplicate": 0}
    seen = {}
    for n in row_numbers:
        row = tab.rows[n]
        if row.hidden:
            skipped["hidden"] += 1
            continue
        if tab.display(row, config.STATUS_COLUMN) != config.READY_STATUS:
            skipped["not_ready"] += 1
            continue
        key = tuple(tab.display(row, c) for c in config.KEY)
        seen.setdefault(key, []).append(n)
        out.append(n)
    dupes = {n for ns in seen.values() if len(ns) > 1 for n in ns}
    skipped["duplicate"] = len(dupes)
    return [n for n in out if n not in dupes], skipped, sorted(dupes)


def build_csv(tab, row_numbers):
    """Write what the sheet shows, column by header title."""
    missing = [c for c in config.UPLOAD_COLUMNS if c not in tab.headers]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(config.UPLOAD_COLUMNS)
    for n in row_numbers:
        w.writerow([tab.display(tab.rows[n], c) for c in config.UPLOAD_COLUMNS])
    return buf.getvalue()


def _num(text):
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def verify(tab, row_numbers, csv_text):
    """Read the file back and compare it, row by row and value by value."""
    problems = []
    rows = list(csv.reader(io.StringIO(csv_text)))
    if not rows or rows[0] != config.UPLOAD_COLUMNS:
        return [f"header is {rows[0] if rows else 'empty'}"]
    body = rows[1:]
    if len(body) != len(row_numbers):
        problems.append(f"file has {len(body)} rows, sheet selection has {len(row_numbers)}")
    for i, (n, got) in enumerate(zip(row_numbers, body), start=1):
        for col, value in zip(config.UPLOAD_COLUMNS, got):
            want = tab.display(tab.rows[n], col)
            if value != want:
                problems.append(f"file row {i}, {col}: file has {value!r}, sheet shows {want!r}")
        for col in ("promo_price", "promo_stock"):
            value = got[config.UPLOAD_COLUMNS.index(col)]
            if _num(value) is None:
                problems.append(f"file row {i}, {col}: {value!r} is not a number")
    return problems
