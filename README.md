# MarketPulse - Team g04-t20

MarketPulse is a market monitor: pick an instrument, compare it with the S&P 500,
and see its prices, performance and risk in a Dash dashboard that refreshes itself.

## Team

| Full name | GitHub username |
|---|---|
| Russell FOLEFACK ZEBAZE | @Russell-9 |
| Kavinthan RASENTHIRAM | @kavinthanrasenthiram |

Lina ABBES (@abbeslina-create) contributed to the labs and checkpoints A-C and
left the team before the final project.

## Quick start (clean Linux box)

```bash
git clone https://github.com/Russell-9/esilv-marketpulse-g04-groupe20.git
cd esilv-marketpulse-g04-groupe20
./scripts/run.sh
```

`scripts/run.sh` creates `.venv` if needed, installs `requirements.txt` and starts
the dashboard on http://127.0.0.1:8050 (stop with Ctrl+C).
On Ubuntu, `python3-venv` must be installed.

## Features

- Instrument picker: AAPL, MSFT, NVDA, compared with SP500 (S&P 500)
- Performance: period return, relative performance, base 100 chart
- Risk: annualised volatility and max drawdown
- Auto refresh every 60 seconds (`dcc.Interval`), with the last update time
- The page never crashes: if no data is available, a red message is shown

## Data layer

One interface for the whole app: `get_prices(ticker)` in `src/data_layer.py`.

1. Cache: `data/cache/<ticker>.json`, reused for 15 minutes (git-ignored)
2. Yahoo Finance (live, needs internet)
3. Bloomberg stage - APPROVED_SAMPLE (`src/providers/bloomberg_provider.py`;
   the LIVE path is written but only runs in the instructor-approved environment)
4. Local CSV sample (`data/sample/prices.csv`)

Each source runs in `try/except`: the first one that works wins.
The dashboard shows which source answered, for example `AAPL: yahoo (cache)`.

## Architecture

```text
src/providers/    Yahoo and Bloomberg adapters -> canonical rows
src/data_layer.py get_prices(): cache + fallback between providers
src/analytics.py  alignment, returns, base 100, volatility, max drawdown
src/main.py       build_market_snapshot(ticker) + terminal output
src/dashboard.py  Dash app: dropdown, auto refresh, charts
scripts/run.sh    one command to install and run
```

Terminal version: `python src/main.py` (from the repository root, inside `.venv`).

## Environment constraints

- Python 3. On Ubuntu, creating `.venv` may require the `python3-venv` package.
- Bloomberg LIVE only works in the instructor-approved Bloomberg environment.
- In GitHub Codespaces, open the forwarded port 8050 to view the dashboard.

## Continuous integration

- `.github/workflows/ci.yml` runs on every push and pull request: `lint` (ruff check,
  ruff format --check), then `test` (pytest), only if lint is green.
- `.github/workflows/release.yml` runs on every merge into `main`: it reuses the CI,
  then `scripts/next_version.sh` computes the next SemVer tag from the Conventional
  Commits (`feat:` -> MINOR, `fix:` -> PATCH, `!` -> MAJOR, others -> no tag).
- `main` is protected: a pull request with green `lint` and `test` is required.

Run the checks locally:

```bash
ruff check .
ruff format --check .
pytest -q
```

Note: on 30 December 2026, GitHub-hosted runners stayed in "Waiting for a runner"
for hours. PRs #34 to #40 were merged after running the same checks locally
(screenshots in the PRs). The runners came back at 22:15: #41 and the `v1.0.0`
release went through the normal CI and release workflows.

## Evidence

Individual checkpoint evidence is stored in `evidence/checkpoint-a/`,
`evidence/checkpoint-b/` and `evidence/checkpoint-c/`, one folder per GitHub username.

---

Course: MESIFI472326 - Python, Git, Linux · ESILV A4