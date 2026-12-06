---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.5.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-06"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models project status

This document shows at a glance where PoW Security Models stands: the latest release, the current milestone, the open review cycle, the status of every milestone from `M0` through `M5`, and the dependency-ordered next steps; [MILESTONES](MILESTONES.md) owns the delivery plan.

## 1. Current baseline

Subsections 1.1 to 1.4 keep apart the latest release, the current milestone, the open review cycle, and the status of every milestone.

### 1.1 Latest release

The latest tagged release is `v1.2.0` (`dc836b1`, February 17, 2026; final `v1` submission commit `4efd0e1`; preprint `DOI: 10.5281/zenodo.18675186`, concept `DOI: 10.5281/zenodo.18673975`), preserved unchanged for baseline reproducibility under [legacy](../legacy/README.md) and verified by SHA-256 in [PROVENANCE](../legacy/PROVENANCE.md). On December 6, 2026, the repository migrated its default branch from `trunk` to `main`, adopted Project Scaffolder `2.0.1` (standard set `2.0.1`, modules `rust` and `shell`, `MIT` license), and initialized the `powsec-core` Rust workspace for the `v2.0.0` coupled simulation engine.

### 1.2 Current milestone

The current milestone is `M0` (*Repository normalization, architecture, and requirements*), started on December 6, 2026, targeting release `v2.0.0`. The Scaffolder `2.0.1` layout, `legacy/` preservation split (`python-v1/`, `paper-v1/`, and [PROVENANCE](../legacy/PROVENANCE.md) `0.1.0`), hardened `powsec-core` crate (`ProtocolScheduleConfig` without production `Default` literals, `#[non_exhaustive]` `ConfigError` with `Display`/`Error` and finite overflow checks, `13/13` tests, `100.00%` line/function/region coverage), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`0.4.0`, `PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.3.0`, complete Markov state vector, conditional Poisson arrival splitting, fluid-weight fee clearing, expected-revenue miner dispatch, dynamic cohort-to-pool routing, closed Engine 5 stock-and-flow cascades with continuous-time Ornstein-Uhlenbeck impact, `(path, stage)` `ChaCha20Rng` draw schedule, bijective Sobol design, and `M3` outcome-to-artifact scoring matrix), [data](../data/README.md) (`0.2.0`, point-in-time `M1` vintage policy), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.2.0`), [scenario.schema.json](../configuration/scenario.schema.json) with [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json), and the `M0`–`M5` delivery plan are in place on `main`.

### 1.3 Open review cycle

Two independent `M0` peer reviews assessed against `582dde7d847b886fcd8315b0bb4358f63f19c38b` are active in [reviews](../reviews/README.md) with all `25/25` finding verdicts decided (`accepted`): [review-20261206-01](../reviews/review-20261206-01.md) (`0.3.0`, `in-progress`, mathematical and scenario-schema review: `4/16` findings `done` — `F-11`, `F-13`, `F-15`, `F-16`; `11/16` `in-progress` with `CONCEPT` `0.3.0` completed and Wave 3 schema/contract updates remaining; `1/16` `open` for Wave 3 `F-10`) and [review-20261206-02](../reviews/review-20261206-02.md) (`0.3.0`, `in-progress`, architectural and systems-coupling review: `4/9` findings `done` — `F-01`, `F-02`, `F-07`, `F-08`; `3/9` `in-progress` with `CONCEPT` `0.3.0` completed; `2/9` `open` for Wave 3 `F-05` and `F-09`).

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | **Current** since 2026-12-06 (target `v2.0.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0` archive, `powsec-core` skeleton, `CONCEPT` `0.3.0`, `PSM-REQ-001..008`, and peer review |
| M1 Empirical dataset freeze and provenance corpus (`2023–2026`) | Planned (target `v2.0.0`) | Schema-validated, SHA-256-pinned BTC epoch, miner 10-Q/10-K, AI/HPC equity-beta, `BIP-110`, and ETF/treasury (`MSTR`/MSCI) snapshots in `data/` |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | Five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, Sobol indices, property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Complete `M0` remediation Wave 3 across `configuration/scenario.schema.json`, `configuration/baseline-bitcoin-2026.json`, `concept/SCENARIO-CONTRACT.md` (`0.3.0`), `docs/MILESTONES.md` (`0.4.0`), and positive/negative `configuration/fixtures/` wired into `project-manifest.json` `schema_fixtures` (`ENG-036`) to align every new `CONCEPT.md` `0.3.0` parameter key and close the remaining `17` review findings (`01/F-01..F-10, F-12, F-14` and `02/F-03..F-06, F-09`).
2. Run independent final architecture and mathematical/schema verification on the completed `M0` package, fold any delta findings, and submit `M0` for design-authority acceptance.
3. Upon `M0` acceptance, execute `M1` (`2023–2026` point-in-time SHA-256-pinned empirical calibration snapshots in `data/`) followed by `M2` (`powsec-core` and `powsec-cli` coupled simulation and Sobol sensitivity suite).

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
