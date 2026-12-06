---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.9.0"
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

The current milestone is `M0` (*Repository normalization, architecture, and requirements*), started on December 6, 2026, targeting release `v2.0.0`. The Scaffolder `2.0.1` layout, `legacy/` preservation split (`python-v1/`, `paper-v1/`, and [PROVENANCE](../legacy/PROVENANCE.md) `0.2.0` documenting exact `v1.2.0` archival normalization scope), hardened `powsec-core` crate (`ProtocolScheduleConfig` without production `Default` literals, `#[non_exhaustive]` `ConfigError` with `ArithmeticOverflow`/`ArithmeticUnderflow`, `Display`/`Error`, and `14/14` unit tests), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`0.4.0`, `PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.6.1`, single-writer six-stage pipeline with Table 1 warm-up, jump-time-segmented Brownian-bridge minima, one-time soft-fork activation purge, post-retarget expected-revenue dispatch with closed piecewise zero-draw branch, canonical loader routing normalization and clamped signaling simplex, `1/day` permanent impact and closed corporate debt-waterfall / zero-volume execution settlement, cryptographic `(path, stage, step)` `ChaCha20Rng` keys with configurable block/word ceilings, conditional outer-net RQMC Sobol design with deterministic mixed-null handling, exact conjugate Poisson-Gaussian `M3` conditional jump-posterior law with per-observation certified adaptive tail truncation up to $N_{J,\max}$, and partitioned Table 3 scoring matrix with split DAA vs. named-miner capitulation curves), [data](../data/README.md) (`0.3.0`, [dataset-manifest.schema.json](../data/dataset-manifest.schema.json) and SHA-256-pinned [synthetic-baseline-manifest.json](../data/synthetic-baseline-manifest.json)), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.5.1`), [scenario.schema.json](../configuration/scenario.schema.json) (`schema_version: "0.5.0"`) with stationary [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) (`max_posterior_jump_count: 64`) and `ENG-036` `schema_fixtures` ([fixtures](../configuration/fixtures/README.md) `0.3.0`, `2` valid and `9` negative fixtures), and the `M0`–`M5` delivery plan ([MILESTONES](MILESTONES.md) `0.6.1`, including 14-day `M2` Gates `M2.1`–`M2.4` and named edge-case tests) are in place on `main`, accompanied by the expanded empirical and architectural [VISION.html](../VISION.html) and the draft [M0 showcase](showcase/M0.html).

### 1.3 Open review cycle

Two independent `M0` peer reviews assessed against `582dde7d847b886fcd8315b0bb4358f63f19c38b` are closed with all `25/25` finding verdicts decided (`accepted`) and all `25/25` remediation findings verified `done` in [reviews](../reviews/README.md): [review-20261206-01](../reviews/review-20261206-01.md) (`0.4.0`, `done`, `16/16` findings `done`) and [review-20261206-02](../reviews/review-20261206-02.md) (`0.4.0`, `done`, `9/9` findings `done`). Following subsequent multi-wave architectural and numerical verification (`f79213b`), the completed `M0` package—including [VISION.html](../VISION.html) and the draft [M0 showcase](showcase/M0.html)—awaits design-authority sign-off.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | **Current** since 2026-12-06 (target `v2.0.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1`, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `dataset-manifest` + `11` fixtures, `PSM-REQ-001..008` |
| M1 Empirical dataset freeze and provenance corpus (`2023–2026`) | Planned (target `v2.0.0`) | Schema-validated, SHA-256-pinned BTC epoch, miner 10-Q/10-K, AI/HPC equity-beta, `BIP-110`, and ETF/treasury (`MSTR`/MSCI) snapshots in `data/` |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | 14-day gated delivery (`M2.1`–`M2.4`) of five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, bijective Sobol indices, and property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Complete design-authority verification and acceptance of the `M0` specification and showcase package ([VISION.html](../VISION.html), [M0 showcase](showcase/M0.html), `CONCEPT` `0.6.1`, `SCENARIO-CONTRACT` `0.5.1`, `scenario.schema.json` `0.5.0`, `dataset-manifest.schema.json`, `baseline-bitcoin-2026.json`, `schema_fixtures`, `powsec-core`, and `MILESTONES` `0.6.1`).
2. Upon `M0` acceptance, execute `M1` (`2023–2026` point-in-time SHA-256-pinned empirical calibration snapshots in `data/`).
3. Following `M1` data-audit approval, execute `M2` Gates `M2.1`–`M2.4` (`powsec-core` and `powsec-cli` coupled simulation and bijective Sobol sensitivity suite) toward `v2.0.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
