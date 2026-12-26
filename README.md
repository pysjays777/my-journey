<p align="center">
  <img src="docs/banner.png" alt="Operations Automation Portfolio: five projects with their charts" width="100%">
</p>

<p align="center">
  <a href="https://github.com/pysjays777/my-journey/actions/workflows/ci.yml"><img src="https://github.com/pysjays777/my-journey/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-3776AB?logo=python&logoColor=white" alt="Python 3.10 to 3.12">
  <img src="https://img.shields.io/badge/tests-37%20passing-16a34a" alt="37 tests">
  <img src="https://img.shields.io/badge/dependencies-standard%20library-0f766e" alt="Standard library only">
  <img src="https://img.shields.io/badge/data-100%25%20synthetic-64748b" alt="Synthetic data">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

# My Journey: Operations Automation

I'm Jayden (Ho Hao Jie). I've worked in e-commerce pricing operations since 2021, and I build the automation my team runs on. This repo holds runnable concept versions of that work, plus two side projects.

Each project is a small, tested Python package with its own README and a chart drawn from its own demo data. The production versions stay private, so everything here is written fresh and every name, number, price and threshold is made up.

## Highlights

- **Transfer Check** is rolled out in my team and has been checked against **360+ promotion IDs**.
- **The promotion assistant**, in beta at work, cut a multi-step lookup from **1 to 2 hours to about 5 minutes**.
- **37 automated tests** run on every push across Python 3.10, 3.11 and 3.12.
- **No dependencies** for the demos: clone and run with plain Python.

## Projects

| | Project | Problem it solves | Built with |
|---|---|---|---|
| <img src="transfer-check/docs/price-risk.png" width="180"> | **[Transfer Check](transfer-check/)**<br><sub>Risk control · Production at work</sub> | A wrong promo price can sell stock at a loss within minutes. Four gates catch it: file vs sheet, price-risk scoring, team-lead hold and release with an audit log, live vs approved. | Python · Apps Script in production |
| <img src="promo-assistant/docs/tool-calls.png" width="180"> | **[Promotion assistant](promo-assistant/)**<br><sub>AI agent · Beta at work</sub> | Answers "is this shop in a promotion, who owns it, what's the price?" The model only proposes tool calls; code decides what runs, so restricted prices need an access check. | Python · LLM tool use |
| <img src="kpi-pipeline/docs/kpi-dashboard.png" width="180"> | **[KPI reporting pipeline](kpi-pipeline/)**<br><sub>Data pipeline · Production at work</sub> | Messy request logs become daily KPIs: deduped by ticket, safe to re-run, mixed date formats handled, bad rows set aside with a reason. | Python · Sheets/Drive APIs · Google Sheets pivot tables in production |
| <img src="support-triage/docs/triage-day.png" width="180"> | **[Support triage](support-triage/)**<br><sub>AI pipeline · Side project</sub> | Customers write in bursts. Each burst is analysed once, small talk is skipped, and the model's answer is checked in code before a ticket opens. | Python · Claude API interface |
| <img src="crypto-research/docs/research-terminal.png" width="180"> | **[Crypto research terminal](crypto-research/)**<br><sub>Analytics · Side project</sub> | Signals must pass a risk gate before any paper trade: 1% risk cap, daily loss limit, cooldown. No real orders, ever. | Python · React in the full version |

## How I build

- **Rules live in code, not in prompts.** A model can propose; code decides.
- **Missing data is never treated as safe.** It's reported as incomplete.
- **Re-running is always safe.** Every pipeline is idempotent and dedupes by key.
- **Every decision leaves a trace.** Holds, releases and refusals are logged.
- **Tests prove the guard rails**, including "what if the model skips the check".

## Quick start

```bash
git clone https://github.com/pysjays777/my-journey.git
cd my-journey
python3 run_all.py                    # runs all 37 tests

cd transfer-check && python3 -m transfer_check     # any project's demo
```

To redraw the charts:

```bash
pip install -r requirements-charts.txt
python3 run_all.py --charts && python3 make_banner.py
```

## Repository layout

```
my-journey/
├── transfer-check/      price-risk controls for promotion uploads
├── promo-assistant/     tool-using chat assistant with code-enforced rules
├── kpi-pipeline/        incremental KPI pipeline with data-quality checks
├── support-triage/      burst-aware chat triage with validated model output
├── crypto-research/     signals, risk gate and paper trades
├── docs/                banner image
├── run_all.py           runs every test suite (and charts with --charts)
└── .github/workflows/   CI on Python 3.10 to 3.12
```

Each project folder follows the same shape: a package, `tests/`, `charts.py`, `docs/` and a README.

## License

[MIT](LICENSE)
