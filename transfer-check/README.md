[← Back to portfolio](../README.md)

# Transfer Check: concept demo

![Price risk on a made-up batch of 400 promo rows](docs/price-risk.png)

A small, runnable demo of how I built **Transfer Check**, a set of risk controls for promotion price uploads in e-commerce pricing operations.

The real tool runs in production at my job. It is rolled out to the team and has been checked against **360+ promotion IDs**. This repo is a clean-room concept version: the code here is written from scratch, and every number, rule and row is made up. It contains no employer code, data, sheet names or thresholds.

## The problem

A promotion batch goes from an approved sheet, to an upload file, to the live platform. Things break at each hand-off:

- the export picks columns by position, so a reordered sheet puts the wrong number in the price column
- a cell shows `12.90` but holds `12.899999999`, and the raw value is what gets exported
- hidden or not-yet-approved rows slip into the file
- the same item appears twice with two prices
- a price typed one digit short goes live and sells stock at a loss

Each one is small. At campaign scale, any one of them can cost real money in minutes.

## How it works

```
approved sheet ──► Gate 1 ──► Price-risk rules ──► Hub (hold / release) ──► upload ──► Gate 2
                 file = sheet?   how big is the drop?   team lead decides      live = approved?
                                                         every step logged
```

1. **Gate 1, file matches sheet** (`gate1.py`). Builds the upload file by column *name*, never position, and writes each value as the sheet shows it. It then reads the file back and compares every row and cell against the sheet. Hidden rows, rows not marked Ready and duplicate items are held back and counted.
2. **Price-risk rules** (`risk.py`). Each row is scored by how far the promo price drops below its reference prices, *and* how much money that drop puts at risk (drop × stock). A 60% drop on one unit is a note. On 40 units it is a hold. Missing reference data is reported as incomplete, never as safe. All maths uses exact decimals.
3. **Hub, hold and audit** (`hub.py`). A batch with a Gate 1 problem or a hold-level risk is held. Only a team lead can release it, with a note. Every submit and decision goes into an append-only audit log.
4. **Gate 2, live matches approved** (`gate2.py`). After upload, what actually went live is compared with what was approved: missing items, changed values, and items that went live without approval.

Rules live in one place (`config.py`), so tightening a threshold is a one-line change that the tests cover.

## Run it

Python 3.10+ and nothing else. Only the chart script needs matplotlib.

```
python3 -m transfer_check                       # walks through every scenario
python3 -m unittest discover -s tests -t .      # 13 tests
python3 charts.py                               # redraws docs/price-risk.png (needs matplotlib)
```

The demo shows an old position-based export being caught, a deep discount on an office chair being held and then released by a lead, and a live price typo plus an unapproved live item being flagged.

## What the production version adds

The production tool runs on Google Apps Script against the team's working sheets, with alerts to team leads when a batch needs their call. The design is the same four steps shown here.
