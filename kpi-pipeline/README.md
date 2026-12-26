[← Back to portfolio](../README.md)

# KPI reporting pipeline: concept demo

![KPI dashboard built from four weeks of made-up requests](docs/kpi-dashboard.png)

Turns a messy stream of team requests into daily KPI tables a dashboard can read. At work my version runs on Python, the Drive and Sheets APIs and Apps Script, with Google Sheets pivot tables for the reporting view. This is a clean-room version with made-up data.

## What it handles

Real request logs are messy. The pipeline:

- **Dedupes by ticket ID**, so a request picked up twice counts once
- **Runs incrementally**: it remembers which tickets it has loaded, so re-running on the same inbox adds nothing (bottom-right panel)
- **Reads mixed date formats** like `2026-11-02 10:00`, `02/11/2026 10:00` and `02 Nov 2026 01:30 PM`
- **Merges name variants** like `amira `, `AMIRA` and `Amira K.` into one owner
- **Sets aside rows it can't trust**, with a reason, instead of dropping them silently
- **Keeps open tickets out of "done"** counts and reports them as backlog

Outputs: completed per day by owner, median hours from request to done, open backlog and a data-quality count.

## Run it

```
python3 -m kpi_pipeline                         # two runs on the same data, prints quality counts
python3 -m unittest discover -s tests -t .      # 6 tests
python3 charts.py                               # redraws docs/kpi-dashboard.png (needs matplotlib)
```
