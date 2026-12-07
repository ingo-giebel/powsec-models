---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.11.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models project status

This document shows at a glance where PoW Security Models stands: the latest release, the current milestone, the open review cycle, the status of every milestone from `M0` through `M5`, and the dependency-ordered next steps; [MILESTONES](MILESTONES.md) owns the delivery plan.

## 1. Current baseline

Subsections 1.1 to 1.4 keep apart the latest release, the current milestone, the open review cycle, and the status of every milestone.

### 1.1 Latest release

The latest tagged release is `v1.3.0` (December 7, 2026), delivering Milestone `M0` accepted by the design authority at reviewed revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8` ([acceptance.json](showcase/acceptance.json), [M0 showcase](showcase/M0.html)): migration from `trunk` to `main` under Project Scaffolder `2.0.1` (`rust`, `shell`, `MIT`), SHA-256-verified archival preservation of the February 17, 2026 `v1.2.0` (`dc836b1`, preprint `DOI: 10.5281/zenodo.18675186`, concept `DOI: 10.5281/zenodo.18673975`) baseline under [legacy](../legacy/README.md) ([PROVENANCE](../legacy/PROVENANCE.md) `0.2.0`), the initial `powsec-core` safe-Rust schedule crate (`14/14` unit tests, `100.00%` coverage), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`0.4.0`, `PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.6.1`), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.5.1`, `171` parameters), [scenario.schema.json](../configuration/scenario.schema.json) (`0.5.0`) with [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) and `11` `ENG-036` [fixtures](../configuration/fixtures/README.md), and the expanded visual [VISION.html](../VISION.html).

### 1.2 Current milestone

The current milestone is `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*), started on December 7, 2026, targeting release `v2.0.0`. The initial scientific prior-art wave of `M1` is complete on `main`: `2,560` unique registry-verified scholarly works and protocol specifications were screened under PRISMA-2020 ([PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.1.0`), admitting `1,140` evaluated domain prior-art `reference-record` files into [literature](../literature/README.md) (`240` `Tier S`, `784` `Tier A`, `115` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,166` total active records across Pillars `P01`–`P10`) while staging `602` verified primary full-text artifacts (`575` `%PDF-` PDFs, `16` protocol/code specs, `11` HTML snapshots) and `1,140` SHA-256 metadata snapshots locally in gitignored `literature/downloads/`. Active `M1` execution now advances to freezing and SHA-256-pinning the `2023–2026` point-in-time empirical calibration snapshots in [data](../data/README.md) (Bitcoin consensus epochs, public miner 10-Q/10-K financials, AI/HPC equity-beta series, pool shares and closed August 2026 `BIP-110` signaling, and Spot ETF plus corporate treasury `MSTR`/MSCI flows).

### 1.3 Open review cycle

No open review cycle is currently pending in [reviews](../reviews/README.md). Both independent `M0` peer-review records (`review-20261206-01` and `review-20261206-02`, all `25/25` findings decided `accepted` and verified `done` in Git history prior to `v1.3.0`) were retired prior to the `v1.3.0` release tag in accordance with `DOC-036`. Independent scientific prior-art and point-in-time dataset audits will open upon completion of the `M1` corpus.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1`, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | **Current** since 2026-12-07 (target `v2.0.0`) | `1,140` evaluated prior-art records in `literature/` (`602` local downloads) delivered; `2023–2026` SHA-256 dataset snapshots in `data/` in progress |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | 14-day gated delivery (`M2.1`–`M2.4`) of five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, bijective Sobol indices, and property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Freeze, schema-validate, and SHA-256-pin the `2023–2026` point-in-time empirical dataset snapshots (`2026-02-17T23:59:59Z` ex-ante vs. `2026-12-06T23:59:59Z` ex-post vintages) in [data](../data/README.md), incorporating the `BIP-110` closed-signaling and `src/pow.cpp` header-timestamp constraints established in [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md).
2. Complete independent `M1` prior-art and point-in-time data-audit verification and assemble the `M1` milestone showcase.
3. Execute `M2` Gates `M2.1`–`M2.4` (`powsec-core` and `powsec-cli` coupled simulation and bijective Sobol sensitivity suite) toward `v2.0.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
