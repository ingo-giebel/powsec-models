---
title: "PoW Security Models"
document_type: "readme"
status: "current"
version: "0.11.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-24"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.18675186.svg)](https://doi.org/10.5281/zenodo.18675186)

PoW Security Models (`powsec-models`) is an open-source quantitative risk and Monte Carlo simulation framework analyzing systemic vulnerabilities and stabilization mechanics in Bitcoin's Proof-of-Work (`PoW`) security model.

**Main results so far:** Our large simulation predicted a collapse that did not happen. None of 19 models predicted the price. Eight small models for price risk, difficulty and total fees beat simple rules on past data; three of them also passed four further checks on Bitcoin. Five of the eight passed only at the second attempt, and in percentage points, the forecasts of price swings have shown no gain since 2023. Neural networks, small and large, their mixtures with statistical models, further risk models and economic data did not reliably improve on them. In a simple trading rule, a better forecast of the swings did not reliably earn more. In hindsight, several [trading strategies](research/STRATEGIES.md) ended far above holding Bitcoin, mostly because of two falls. Their single daily calls were not reliably better than chance, and a crude calendar rule did as well as most of them. We do not count this as skill and now test eleven of them with play money. The program [trade_signal.py](programs/python/trade_signal.py) shows what one of them would do today. The draft [paper](paper/README.md) explains the tests, and [daily forecasts](forecasts/README.md) test the eight models on new data.

## 1. Released baselines and work toward `v2.1.0`

The DOI above identifies the February study. The repository distinguishes three stages:

- **Frozen `v1.2.0` baseline ([legacy](legacy/README.md)):** Preserves the standalone Python simulation scripts, CSV/PDF outputs, and Quarto/LaTeX manuscript at frozen Git tag `v1.2.0` (`dc836b1`), accompanying the February 17, 2026 study *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model* (Zenodo preprint `v1.1.0`, `DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`; software `v1.1.0`, `DOI: 10.5281/zenodo.18673975`).
- **Released `v2.0.0` Rust architecture ([rust](programs/rust/README.md), [concept](concept/README.md)):** Rebuilds the framework in safe Rust as five coupled engines—discrete 2016-block Poisson difficulty epochs with vulnerability-window dilation, bivariate miner balance-sheet and AI/HPC equity-beta stress, entity-adjusted pool concentration and signaling governance (`BIP-110`), self-regulating congested fee auctions, and state-dependent panic-liquidity cascades across Spot ETFs, CME basis unwinds, and corporate BTC treasuries (`MSTR`/index mechanics)—with bijective RQMC Owen-scrambled Sobol global sensitivity analysis (`powsec-core` and `powsec-cli` `2.0.0`).
- **In progress toward `v2.1.0`:** `M3` adds [powsec-cli backtest](programs/rust/powsec-cli/README.md) to compare the frozen baseline and coupled hindcasts with February–December 2026 observations. The [backtest policy](configuration/backtest-policy.json) defines the scoring, ablation, and warning tests. The [mutation policy](configuration/mutation-policy.json) defines change-scoped qualification against `v2.0.0`. The design authority did not accept `M3` and the `M4` [paper](paper/README.md) on December 23, 2026; both are under revision.

See the [vision](VISION.html), [milestones](docs/MILESTONES.md), [project status](docs/PROJECT-STATUS.md), accepted showcases for [M0](docs/showcase/M0.html), [M1](docs/showcase/M1.html), and [M2](docs/showcase/M2.html), and the draft showcases for [M3](docs/showcase/M3.html) and [M4](docs/showcase/M4.html).

## 2. Repository contents

Table 1 maps every non-hidden root entry of this repository to its responsibility.

**Table 1.** Root directory contents. `Entry` links each file or directory, and `Responsibility` states its role.

| Entry | Responsibility |
|---|---|
| [AGENTS](AGENTS.md) | Contributor and automation operating rules, validation lanes, and commit conventions |
| [BINDING-REQUIREMENTS](BINDING-REQUIREMENTS.md) | Normative architectural invariants (`PSM-REQ-001` through `PSM-REQ-008`) |
| [CHANGELOG](CHANGELOG.md) | Structured record of root-level repository changes |
| [CONTRIBUTING](CONTRIBUTING.md) | Contribution workflow, verification gates, and review standards |
| [LICENSE](LICENSE.md) | Markdown twin of the project `MIT` license (`LICENSE`) |
| [NOTICE](NOTICE.md) | Markdown twin of the copyright and attribution notice (`NOTICE`) |
| [VISION.html](VISION.html) | Self-contained visual project vision with empirical `2024–2026` trajectories, coupled architecture, and repository navigator |
| [concept](concept/README.md) | Coupled `v2.0` mathematical, architectural, and scenario-contract specifications |
| [configuration](configuration/README.md) | Scenarios, runtime, backtest, and mutation policies with Draft 2020-12 JSON schemas |
| [data](data/README.md) | Provenance-pinned empirical `2023–2026` calibration and backtest snapshots |
| [docs](docs/README.md) | Generated engineering/documentation standards, milestones, status, attributions, and glossary |
| [legacy](legacy/README.md) | Frozen `v1.2.0` Python scripts and February 2026 paper artifacts for baseline reproduction |
| [literature](literature/README.md) | Normative external specification and tooling reference entries |
| [open-items](open-items/README.md) | Tracked project open issues, risks, and pending design decisions |
| [forecasts](forecasts/README.md) | Daily forecasts published before the outcome, their rules, scores, and evaluation |
| [research](research/README.md) | Plans, programs, results, and register of the forecast tests up to December 24, 2026, and of the trading strategies, including all failures |
| [paper](paper/README.md) | Manuscript sources, bibliography, and generated vector figures for the `v2.1.0` follow-up study |
| [programs](programs/README.md) | Executable code roots (`programs/rust` simulation and backtest workspace and `programs/shell` validation lanes) |
| [project-manifest.json](project-manifest.json) | Machine-readable Project Scaffolder `2.0.1` manifest, modules, and content areas |
| [reviews](reviews/README.md) | Independent architectural, numerical, and release review records |
| [scratch](scratch/README.md) | Git-ignored local workspace for transient validation summaries and scratch runs |
| [secrets-config-example.json](secrets-config-example.json) | Template showing the structure of optional local credential locators |
| [secrets-config.schema.json](secrets-config.schema.json) | Draft 2020-12 JSON Schema validating `secrets-config.json` |
| [status-reports](status-reports/README.md) | Generated milestone and project status report snapshots |
