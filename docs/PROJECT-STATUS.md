---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.39.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-13"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models project status

This document shows at a glance where PoW Security Models stands: the latest release, the current milestone, the open review cycle, the status of every milestone from `M0` through `M5`, and the dependency-ordered next steps; [MILESTONES](MILESTONES.md) owns the delivery plan.

## 1. Current baseline

Subsections 1.1 to 1.4 keep apart the latest release, the current milestone, the open review cycle, and the status of every milestone.

### 1.1 Latest release

The latest tagged release is `v1.3.0` (December 7, 2026), delivering Milestone `M0` accepted by the design authority at reviewed revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8` ([acceptance.json](showcase/acceptance.json), [M0 showcase](showcase/M0.html)): migration from `trunk` to `main` under Project Scaffolder `2.0.1` (`rust`, `shell`, `MIT`), SHA-256-verified archival preservation of the February 17, 2026 `v1.2.0` (`dc836b1`, preprint `DOI: 10.5281/zenodo.18675186`, concept `DOI: 10.5281/zenodo.18673975`) baseline under [legacy](../legacy/README.md) ([PROVENANCE](../legacy/PROVENANCE.md) `0.2.0`), the initial `powsec-core` safe-Rust schedule crate (`14/14` unit tests, `100.00%` coverage), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`0.4.0`, `PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.6.1` at release, now `0.6.2`), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.5.1`, `171` parameters), [scenario.schema.json](../configuration/scenario.schema.json) (`0.5.0`) with [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) and `11` `ENG-036` [fixtures](../configuration/fixtures/README.md), and the expanded visual [VISION.html](../VISION.html).

On December 13, 2026, design authority Ingo Giebel formally accepted Milestone `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*) at reviewed revision [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f) ([acceptance.json](showcase/acceptance.json), accepted [M1 showcase](showcase/M1.html)) toward planned release `v2.0.0`, freezing `1,161` PRISMA-2020-evaluated domain prior-art sources in [literature](../literature/README.md) (`0.4.0`, `1,187` active records across `P01`–`P10`, [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.5.1`) and `12` point-in-time `2023–2026` empirical calibration and evaluation snapshots across `6` Draft 2020-12 schemas, `21` `ENG-036` data fixtures, and `2` SHA-256 manifests ([ex-ante](../data/empirical-v1-cutoff-20260217-manifest.json) and [evaluation](../data/empirical-m3-eval-20261206-manifest.json)) in [data](../data/README.md) (`0.8.0`).

### 1.2 Current milestone

The current milestone is `M2` (*Coupled Rust simulation engine and sensitivity suite*), activated on December 13, 2026 immediately following `M1` acceptance and targeting release `v2.0.0`. Execution proceeds across the four sequential internal gates defined in [MILESTONES](MILESTONES.md):

- **Gate `M2.1` (active — Slice 1 delivered on `main`):** Delivered pure safe-Rust FIPS 180-4 `sha256`, duplicate-key- and fractional-integer-rejecting UTF-8 `wire_json` (`SCENARIO-CONTRACT` §1.1), and `dataset-manifest.schema.json` raw-file SHA-256 + exact `schema_version` + Table 4 capability/`BIP-110` cross-record verification in `powsec-core` (`21/21` unit tests verifying all `3` manifests and `12` frozen snapshots and rejecting all `8` cross-record Table 4 mutant classes), alongside `2` new registered `0.4.0` Table 4 negative control fixtures (`23` data fixtures total) and closure of [OI-20261213-01-post-m1-dataset-loader-and-wording-followups](../open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md) (`3/3`). Remaining in Gate `M2.1`: full `171`-parameter typed `ScenarioConfig` loader, checked Monte Carlo and Sobol evaluation budgets, canonical loader normalization of tolerance-perturbed routing/nominal shares, log-space Poisson posterior truncation bound verification, RFC 6901 `sobol_dimensions[]` resolution, and cross-field runtime unit tests ([SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) §§1–2).
- **Gate `M2.2` (planned):** Deterministic domain-separated `(path, stage, step)` `ChaCha20Rng` stream keys with fixed ordered draw schedules and Engines 1, 4, and 3, including step-block and RNG-word budget error tests, soft-fork lock-in absorption and disallowed-inscription purge, and entity-adjusted pool HHI bounds.
- **Gate `M2.3` (planned):** Engines 2 and 5 with exact orchestrator cash, BTC inventory, and OTC buffer conservation, jump-time-segmented Brownian-bridge liquidation asymmetry, post-retarget expected-revenue curtailment dispatch, revolver covenant gating, and execution-shortfall permanent insolvency.
- **Gate `M2.4` (planned):** `powsec-cli`, parallel `rayon` runner with ascending path-index reductions, bijective RQMC Owen-scrambled Sobol sensitivity analyzer with $t_{R_{\text{valid}}-1}$ confidence intervals, property tests, and `cargo-mutants` qualification.

### 1.3 Open review cycle

No open review cycle is active and no open review record is filed in [reviews](../reviews/README.md) (`M0` peer-review records were retired before `v1.3.0` per `DOC-036`). Both independent exact-revision architectural and mathematical/schema third delta reviews of `M1` approved reviewed evidence [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f) and draft showcase [`9628785`](https://github.com/IngoGiebel/powsec-models/commit/9628785a7bdd13f3968270647bff67b8b752dd8f) on December 13, 2026 with zero open `P0`, `P1`, or `P2` findings, and design-authority acceptance closed `M1` on the same day. Three nonblocking post-`M1` `P3` follow-ups were completed and closed in Gate `M2.1` Slice 1 ([OI-20261213-01-post-m1-dataset-loader-and-wording-followups](../open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md), `3/3` closed) without modifying any frozen `M1` snapshot bytes or manifest pins.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1` at release, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | Accepted 2026-12-13 (target `v2.0.0`) | `1,161` prior-art records (`literature/` `0.4.0`), `12` point-in-time snapshots + `2` SHA-256 manifests (`data/` `0.8.0` at [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f)), and accepted [M1 showcase](showcase/M1.html) |
| M2 Coupled Rust simulation engine and sensitivity suite | **Current** since 2026-12-13 (target `v2.0.0`) | Gate `M2.1` Slice 1 (`wire_json`, `sha256`, `dataset` loader + cross-record checks, `21/21` tests, `OI-20261213-01` closed); Gates `M2.1` Slice 2 through `M2.4` active |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Complete `M2` Gate `M2.1` Slice 2 in `powsec-core` (typed `171`-parameter `ScenarioConfig` loader, checked Monte Carlo and Sobol evaluation budgets, canonical loader normalization of tolerance-perturbed shares, log-space Poisson posterior truncation bound verification, RFC 6901 `sobol_dimensions[]` resolution, and cross-field runtime unit tests per [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) §§1–2).
2. Deliver `M2` Gates `M2.2`–`M2.4` (`ChaCha20Rng` domain-separated streams, Engines 1–5 with exact cash/BTC/OTC conservation, `powsec-cli`, parallel runner, bijective RQMC Sobol sensitivity analyzer, property tests, and `cargo-mutants` qualification), obtain independent peer approvals and `M2` showcase acceptance, and prepare release `v2.0.0`.
3. Run the `M3` out-of-sample February-vs.-December 2026 backtest and early-warning indicator evaluation toward `v2.1.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`1` closed item: [OI-20261213-01-post-m1-dataset-loader-and-wording-followups](../open-items/OI-20261213-01-post-m1-dataset-loader-and-wording-followups.md), `3/3` completed, `0` register problems).
