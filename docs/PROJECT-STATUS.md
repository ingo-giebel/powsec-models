---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.3.0"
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

The latest tagged release is `v1.2.0` (`4efd0e1`, February 17, 2026; preprint `DOI: 10.5281/zenodo.18675186`, concept `DOI: 10.5281/zenodo.18673975`), preserved unchanged for baseline reproducibility under [legacy](../legacy/README.md). On December 6, 2026, the repository migrated its default branch from `trunk` to `main`, adopted Project Scaffolder `2.0.1` (standard set `2.0.1`, modules `rust` and `shell`, `MIT` license), and initialized the `powsec-core` Rust workspace for the `v2.0.0` coupled simulation engine.

### 1.2 Current milestone

The current milestone is `M0` (*Repository normalization, architecture, and requirements*), started on December 6, 2026, targeting release `v2.0.0`. The Scaffolder `2.0.1` layout, `legacy/` preservation split (`python-v1/` and `paper-v1/`), initial `powsec-core` crate (`ProtocolScheduleConfig` epoch dilation and consensus retarget clamps), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.2.0`), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.1.0`), [scenario.schema.json](../configuration/scenario.schema.json) with [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json), and the `M0`–`M5` delivery plan are in place on `main`.

### 1.3 Open review cycle

No review file is open yet in [reviews](../reviews/README.md); independent `M0` architectural and mathematical/schema reviews are ready to run against the completed `M0` specification and configuration package.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | **Current** since 2026-12-06 (target `v2.0.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0` archive, `powsec-core` skeleton, `CONCEPT`, `PSM-REQ-001..008`, and peer review |
| M1 Empirical dataset freeze and provenance corpus (`2023–2026`) | Planned (target `v2.0.0`) | Schema-validated, SHA-256-pinned BTC epoch, miner 10-Q/10-K, AI/HPC equity-beta, `BIP-110`, and ETF/treasury (`MSTR`/MSCI) snapshots in `data/` |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | Five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, Sobol indices, property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Execute independent architectural and mathematical/schema peer reviews on the `M0` baseline (`CONCEPT`, `SCENARIO-CONTRACT`, `scenario.schema.json`, and `powsec-core`), record them in `reviews/`, and submit `M0` for design-authority acceptance.
2. Upon `M0` acceptance, execute `M1`: curate and pin the `2023–2026` empirical calibration snapshots in `data/` with primary-source provenance and SHA-256 checksums.
3. Implement the five coupled engines, scenario loader, parallel `ChaCha20Rng` Monte Carlo runner, and Sobol sensitivity analyzer in `powsec-core` and `powsec-cli` (`M2`).

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
