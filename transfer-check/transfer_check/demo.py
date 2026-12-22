"""Run every scenario on made-up data and print what each check decided."""
import csv
import io
import os
import tempfile

from . import gate1, gate2, risk
from .hub import Hub
from .sheet import Row, Tab

HEADERS = ["status", "shop_id", "item_id", "item_name", "ref_price", "avg_30d_price", "promo_price", "promo_stock"]


def make_tab():
    rows = [
        # status, shop, item, name, ref, avg30, promo, stock
        ("Ready", "S100", "I001", "Desk lamp", 40.00, 38.00, 34.90, 50),
        ("Ready", "S100", "I002", "USB cable", 9.90, 9.50, 12.899999999999999, 200),   # float noise in the cell
        ("Ready", "S101", "I010", "Office chair", 320.00, 300.00, 99.00, 40),          # deep discount
        ("Draft", "S101", "I011", "Footrest", 60.00, 58.00, 49.00, 30),                # not ready
        ("Ready", "S102", "I020", "Monitor arm", 150.00, 140.00, 129.00, 25),
        ("Ready", "S102", "I020", "Monitor arm", 150.00, 140.00, 119.00, 25),          # duplicate key
        ("Ready", "S103", "I030", "Notebook", 6.00, 6.00, 4.50, 500),
    ]
    tab = Tab("Batch 12-Dec", list(HEADERS), [Row(dict(zip(HEADERS, r))) for r in rows])
    tab.rows[6].hidden = True   # already uploaded yesterday, hidden by the operator
    return tab


def old_style_export(tab, row_numbers):
    """The kind of export Transfer Check replaced: columns taken by position, raw values."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["shop_id", "item_id", "promo_price", "promo_stock"])
    for n in row_numbers:
        v = list(tab.rows[n].values.values())
        w.writerow([v[1], v[2], v[4], v[7]])    # off by one: ref_price lands under promo_price
    return buf.getvalue()


def main():
    log = os.path.join(tempfile.mkdtemp(), "audit.log")
    hub = Hub(log)
    tab = make_tab()
    all_rows = list(range(len(tab.rows)))

    print("== Gate 1: which rows go out ==")
    rows, skipped, dupes = gate1.select_rows(tab, all_rows)
    print(f"exported rows {rows}; held back {skipped}; duplicate rows {dupes}")

    print("\n== Scenario A: the old position-based export ==")
    bad = old_style_export(tab, rows)
    for p in gate1.verify(tab, rows, bad):
        print("  caught:", p)

    print("\n== Scenario B: checked export + price risk ==")
    good = gate1.build_csv(tab, rows)
    problems = gate1.verify(tab, rows, good)
    print("  Gate 1 problems:", problems or "none (file proven to match the sheet)")
    values = [tab.rows[n].values for n in rows]
    top, results = risk.score_batch(values)
    for n, (sev, hits, _incomplete) in zip(rows, results):
        if hits:
            print(f"  row {n} {tab.rows[n].values['item_name']}: {sev} {[(h[0], f'{h[2]}%', f'RM{h[3]}') for h in hits]}")
    decision, reason, notify = hub.submit("B-001", problems, top, values)
    print(f"  hub: {decision} ({reason}); notify lead: {notify}")
    print("  lead reviews the chair price, confirms it is a planned clearance:")
    print("  hub:", hub.lead_decides("B-001", "lead.a", True, "clearance approved by category"))

    print("\n== Gate 2: what went live vs what was approved ==")
    approved = [{"shop_id": r["shop_id"], "item_id": r["item_id"],
                 "promo_price": tab.display(Row(r), "promo_price"), "promo_stock": r["promo_stock"]} for r in values]
    live = [dict(a) for a in approved]
    live[1]["promo_price"] = "1.29"                                  # typo on the platform side
    live.append({"shop_id": "S999", "item_id": "I999", "promo_price": "1.00", "promo_stock": 10})
    for f in gate2.compare_live(approved, live):
        print("  finding:", f)

    print(f"\nAudit log written to {log}:")
    with open(log, encoding="utf-8") as fh:
        print(fh.read().rstrip())


if __name__ == "__main__":
    main()
