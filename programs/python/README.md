---
title: "PoW Security Models figure renderer"
document_type: "readme"
status: "current"
version: "0.16.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models figure renderer

This helper draws disposable publication figures from frozen inputs. It does not run or calibrate a model. See the [figure README](../../paper/figures/README.md) for captions and sources.

## 1. Reproduction

Run these commands from the repository root with `uv` installed. The lock selects Python 3.14.11 and Matplotlib 3.11.2. The output directory is disposable. The manuscript checks require Poppler’s `pdftotext` and `pdfinfo` on `PATH`. Supply `--bundle DIR` to check a fresh backtest instead of the archived inputs.

```sh
export UV_PROJECT_ENVIRONMENT="$PWD/scratch/figures-venv"
export PYTHONDONTWRITEBYTECODE=1
uv run --project programs/python --locked python programs/python/figures.py --output scratch/figures
uv run --project programs/python --locked python programs/python/figures_coupled_nn.py --output scratch/figures
uv run --project programs/python --locked pytest programs/python
```

## 2. Contents

Table 1 describes the helper and its checks.

**Table 1.** Directory contents. `Entry` names the file and `Responsibility` describes its role.

| Entry | Responsibility |
|---|---|
| [figures.py](figures.py) | Matplotlib renderer for the paper |
| [test_figures.py](test_figures.py) | Input integrity and vector output checks |
| [figures_coupled_nn.py](figures_coupled_nn.py) | Deterministic vector renderer for Round 20 Appendix F plates `study-104`--`study-108` |
| [test_figures_coupled_nn.py](test_figures_coupled_nn.py) | Vector, determinism, and numerical alignment checks for plates `study-104`--`study-108` |
| [forecast.py](forecast.py) | Daily forecasts of price swings, falls, fees, volume, the daily span and the next difficulty change, their scoring and their evaluation |
| [test_forecast.py](test_forecast.py) | Known answers, no look-ahead, bad input, and scoring rules of the forecasts |
| [trade_signal.py](trade_signal.py) | Instruction to buy, sell or hold Bitcoin, world shares or Treasury bills, from the joint model of the paper, and its record since 2020 |
| [test_trade_signal.py](test_trade_signal.py) | Rule, costs, network, stress alarm, value of the calls, no look-ahead and a planted wave |
| [test_layout_and_public_pages.py](test_layout_and_public_pages.py) | Checks PDF math and layout, manuscript float citations, and public edition counts against the PDF, provenance register, study plates, and supplementary catalog |
| [test_literature_register.py](test_literature_register.py) | Bibliography integrity, literature-register metadata hygiene, duplicate-rationale guard, and corpus count parity checks |
| [test_manuscript_claims.py](test_manuscript_claims.py) | Quantitative manuscript-claim alignment checks against archived result files and retracted-phrase regression guards |
| [test_reproduction_table.py](test_reproduction_table.py) | Appendix W reproducibility-table coverage, digest/count parity, verification command execution, and negative checks |
| [pyproject.toml](pyproject.toml) | Interpreter and dependency requirements |
| [uv.lock](uv.lock) | Exact package resolutions |
| [osv-scanner.toml](osv-scanner.toml) | Audit policy with reasoned exceptions for tool packages |
| [CHANGELOG](CHANGELOG.md) | Changes to the renderer |
