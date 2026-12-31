---
title: "PoW Security Models"
document_type: "readme"
status: "current"
version: "0.23.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25836458.svg)](https://doi.org/10.5281/zenodo.25836458)

PoW Security Models (`powsec-models`) is an open-source quantitative risk and Monte Carlo simulation framework analyzing systemic vulnerabilities and stabilization mechanics in Bitcoin's Proof-of-Work (`PoW`) security model.

**Main results so far:** Our large simulation predicted a collapse that did not happen; repairing its one-way fund outflows and block miner shutdowns under the February 17 cutoff ended simulated fund depletion (`87.3%` holdings retained), yet relative to `v2.1.0` (`May 30, 2026`) full coupled feedback still collapsed mining `16–17` days earlier with both repairs (`May 13–14`; `20` days earlier on `May 10` with the fund-flow repair alone, and `6` days later on `June 5` with the miner tariff-band repair alone) and lost to simple persistence on three of four channels of an untouched December 7–24, 2026 holdout. We therefore turned to small models that end in one decision per day: buy, sell or hold. Our joint model holds Bitcoin only if neither of its two parts warns. One part joins a four-year rhythm learned from past prices with a small neural network that studied 98 other markets; the other watches banks, bonds and expected volatility. In hindsight, it turned $100,000 of January 2020 into $4.5 million, against $0.68 million for holding Bitcoin, with a largest fall of 36% instead of 77%, and beat 99.97% of random strategies. This is no proof: we knew these years, most of its gain over the first part alone came in 2021, a calendar rule without a model made $3.4 million, and on 98 other markets the warnings did not help. A network that looks for great falls in the price alone, without any rhythm, failed on 483 coins. For shares, with a century of data, ten kinds of networks recognized danger better than chance, but not clearly better than the latest swings; adding 14 US interest-rate, yield-curve, credit-spread, and valuation signals lowered post-1989 accuracy on 12 untouched countries (`0.645` vs. `0.655` swing and `0.670` price-only) and failed both primary tests. The program [trade_signal.py](programs/python/trade_signal.py) prints today's call. Eight further models for price risk, difficulty and total fees beat simple rules on past data; three of them also passed four further checks. The [daily forecasts](forecasts/README.md) test the eight models on new data.

**Current edition.** The [`183`-page working paper](paper/paper.pdf) has `123` embedded plates, including a `56`-plate neural network field guide and `5` Round 20 coupled-network plates. It also includes an illustrated textbook, a glossary and an index. The [figures](paper/figures/README.md) directory contains `128` governed vector figure pairs: `124` study plates and `4` archived CLI figures, each in PDF and SVG.

The [research register](research/provenance.csv) lists `852` provenance files, including `340` Python scripts. The [supplementary catalog](supplementary/README.md) covers `2,487` model evaluations across `23` stages. Of `338` main tests planned before the run, `25` passed the catalog rule (`7.40%`). The baseline includes `12` planned scorecard comparisons whose simple benchmarks were specified after the fact. The [nine-sheet workbook](supplementary/model-outcomes-overview.xlsx) also comes with CSV and JSON copies.

## 1. Released baselines through `v2.2.0` and active `M7`–`M8` roadmap

The DOI above identifies the current study, *Buy, Sell or Hold? Decision Models for Bitcoin After a Collapse Forecast That Failed* (Zenodo preprint `2.2.0`, December 31, 2026). It continues the February study, `DOI: 10.5281/zenodo.18675186`. The repository distinguishes five stages:

- **Frozen `v1.2.0` baseline ([legacy](legacy/README.md)):** Preserves the standalone Python simulation scripts, CSV/PDF outputs, and Quarto/LaTeX manuscript at frozen Git tag `v1.2.0` (`dc836b1`), accompanying the February 17, 2026 study *Quantitative Risk Assessment of Bitcoin's Proof-of-Work Security Model* (Zenodo preprint `v1.1.0`, `DOI: 10.5281/zenodo.18675186`, preprint Concept `DOI: 10.5281/zenodo.18675185`; software `v1.1.0`, `DOI: 10.5281/zenodo.18673975`).
- **Released `v2.0.0` Rust architecture ([rust](programs/rust/README.md), [concept](concept/README.md)):** Rebuilds the framework in safe Rust as five coupled engines—discrete 2016-block Poisson difficulty epochs with vulnerability-window dilation, bivariate miner balance-sheet and AI/HPC equity-beta stress, entity-adjusted pool concentration and signaling governance (`BIP-110`), self-regulating congested fee auctions, and state-dependent panic-liquidity cascades across Spot ETFs, CME basis unwinds, and corporate BTC treasuries (`MSTR`/index mechanics)—with bijective RQMC Owen-scrambled Sobol global sensitivity analysis (`powsec-core` and `powsec-cli` `2.0.0`).
- **Released `v2.1.0` backtest, decision-model monograph, and pre-trade live freeze (`M3` + `M4`):** `M3` adds [powsec-cli backtest](programs/rust/powsec-cli/README.md) (`powsec-core` and `powsec-cli` `2.1.0`) under [backtest policy](configuration/backtest-policy.json) and [mutation policy](configuration/mutation-policy.json) (`7,737` change-scoped mutants across `25` scopes, `0` missed) to score frozen `v1.2.0`, simple benchmarks (`10/11` wins over the coupled simulation), and February–December 2026 `r2` observations. `M4` delivers twelve reproducible forecast and trading-strategy rounds in [research](research/README.md) (`624` files in the release register, `275` executable scripts, including negative findings across `483` coins and `10` neural architectures over `100` years of shares), the `114`-page study and `15`-section illustrated textbook in [paper](paper/README.md), eleven prospective [daily forecasts](forecasts/README.md), and the December 24, 2026 pre-trade freeze of thirteen [strategy-live](research/strategy-live/README.md) models ahead of the December 28 first trade.
- **Released `v2.2.0` macro-credit and adaptive network evaluation, simulation repairs, and live track (`M5`):** Milestone `M5` (`powsec-core` and `powsec-cli` `2.2.0`, accepted December 31, 2026) completed and published `Track M5.1` (Round 13 / Strategy test 9 in [round-13-strategy](research/round-13-strategy/README.md) as a negative finding for exogenous US macro-credit signals in self-rebuilding networks), `Track M5.2` (Round 14 coupled simulation Spot ETF proportional-flow and exploratory miner tariff-band repairs in [round-14-simrepair](research/round-14-simrepair/README.md) with standalone recalculation `recalc14.py`, showing `87.3%` ETF custody retention yet continued coupled hashrate collapse and persistence wins on `3/4` untouched December 7–24 holdout channels), and Rounds 15–20 ([round-15-selfmod](research/round-15-selfmod/README.md), [round-16-tdnn](research/round-16-tdnn/README.md), [round-17-policy](research/round-17-policy/README.md), [round-18-horizons](research/round-18-horizons/README.md), [round-19-selforg](research/round-19-selforg/README.md), [round-20-coupled-rust](research/round-20-coupled-rust/README.md): `0/42` primary tests passed across self-modifying learners, time-delay windows, Buy/Sell/Hold policies, multi-horizon allocation, self-organizing networks with post-hoc repairs, and safe-Rust coupled cyclic dual-NN policies, all six verified by standalone second programs `recalc15.py`–`recalc20.py`), alongside ongoing `Track M5.3` prospective live logging from December 28, 2026.
- **Published preprint (`M6`) and active `M7`–`M8` roadmap:** Milestone `M6` verified the tagged `v2.2.0` release in a clean clone and published the study on Zenodo (`DOI: 10.5281/zenodo.25836458`, accepted December 31, 2026). Milestone `M7` is now current; with `M8`, it presents the findings to a technical community in a two-part report series ([milestones](docs/MILESTONES.md)).

See the [vision](VISION.html), [milestones](docs/MILESTONES.md), [project status](docs/PROJECT-STATUS.md), and the accepted showcases for [M0](docs/showcase/M0.html), [M1](docs/showcase/M1.html), [M2](docs/showcase/M2.html), [M3](docs/showcase/M3.html), [M4](docs/showcase/M4.html), [M5](docs/showcase/M5.html), and [M6](docs/showcase/M6.html).

## 2. Repository contents

Table 1 maps every non-hidden root entry of this repository to its responsibility.

**Table 1.** Root directory contents. `Entry` links each file or directory, and `Responsibility` states its role.

| Entry | Responsibility |
|---|---|
| [AGENTS](AGENTS.md) | Contributor and automation operating rules, validation lanes, and commit conventions |
| [BINDING-REQUIREMENTS](BINDING-REQUIREMENTS.md) | Normative architectural invariants (`PSM-REQ-001` through `PSM-REQ-008`) |
| [CHANGELOG](CHANGELOG.md) | Structured record of root-level repository changes |
| [CONTRIBUTING](CONTRIBUTING.md) | Contribution workflow, verification gates, and review standards |
| [LICENSE](LICENSE) | MIT license of the project-authored software, configuration, and schemas |
| [LICENSE](LICENSE.md) | Markdown copy of the MIT license, with the `CC-BY-4.0` scope of the manuscript and figures |
| [NOTICE](NOTICE) | Copyright and attribution notice: MIT for software, configuration, and schemas, `CC-BY-4.0` for the manuscript and project-authored figures under `paper/`, and third-party licenses in [ATTRIBUTIONS](docs/ATTRIBUTIONS.md) |
| [NOTICE](NOTICE.md) | Markdown copy of the notice |
| [README](README.md) | Project overview, current findings, and repository contents |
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
| [paper](paper/README.md) | Manuscript sources, bibliography, and figures of the follow-up working paper, edition `2.2.0` released in `v2.2.0` (standalone preprint deposit scheduled in `M6`) |
| [programs](programs/README.md) | Executable code roots (`programs/rust` simulation and backtest workspace and `programs/shell` validation lanes) |
| [project-manifest.json](project-manifest.json) | Machine-readable Project Scaffolder `2.0.1` manifest, modules, and content areas |
| [reviews](reviews/README.md) | Independent architectural, numerical, and release review records |
| [scratch](scratch/README.md) | Git-ignored local workspace for transient validation summaries and scratch runs |
| [secrets-config-example.json](secrets-config-example.json) | Template showing the structure of optional local credential locators |
| [secrets-config.schema.json](secrets-config.schema.json) | Draft 2020-12 JSON Schema validating `secrets-config.json` |
| [status-reports](status-reports/README.md) | Generated milestone and project status report snapshots |
| [supplementary](supplementary/README.md) | Reproducible nine-sheet Excel workbook (`model-outcomes-overview.xlsx`), CSVs, and JSON manifest cataloging every tested and failed model across all `23` empirical stages |

## 3. Check it yourself

You can verify the results at three depths. Run the commands from the repository root; levels 1 and 2 need Python 3.14 and `uv`, and `uv` downloads the locked packages on first use. Table 2 states what each level shows.

**Table 2.** Verification depths. `Level and time` names the effort, `Commands` what to run, and `What it shows, and what not` the limit of the proof.

| Level and time | Commands | What it shows, and what not |
|---|---|---|
| 1, about one minute | Listing 1 | Files match their recorded hashes, and the money of the strategies follows from the stored daily calls; not how the calls were made |
| 2, under 30 minutes | Listing 2 | The first comparison runs again to the published result, and the tests pass; most other results stay "not computed" |
| 3, hours and downloads | [research](research/README.md) section 3, [strategy-live](research/strategy-live/README.md) | Rounds run again from downloaded data; providers may revise data, and some steps need PyTorch and an Apple graphics chip |

Level 1 checks the hashes and then recalculates the strategies against random ones.

```sh
python3.14 -B research/run.py verify
uv run --project programs/python --locked python -B research/checks/share-matched-null.py --json
```

**Listing 1.** Level 1: hashes and the money behind the main table.

Besides Python 3.14 and `uv`, level 2 needs Cargo with the Rust toolchain that [rust-toolchain.toml](programs/rust/rust-toolchain.toml) pins, because the reproduction-table tests build and run `powsec-cli`. It also needs a full Git clone with its release tags: the checks of the manuscript, the public pages, the figures, and the reproduction table that read Git tags and commit history fail in a tagless ZIP archive. The layout tests also need XeLaTeX and Poppler.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3.14 -B research/run.py prepare scratch/research-work
uv run --project programs/python --locked python -B research/run.py step scratch/research-work first-comparison
python3.14 -B research/run.py compare scratch/research-work
uv run --project programs/python --locked pytest programs/python
```

**Listing 2.** Level 2: the first comparison from the data in the repository, and the Python tests.
