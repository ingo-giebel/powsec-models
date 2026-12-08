---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.14.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-08"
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

The current milestone is `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*), started on December 7, 2026, targeting release `v2.0.0`. Both primary implementation waves of `M1` are now delivered on `main`:

- **Scientific prior-art evaluation ([literature](../literature/README.md) `0.3.0`, [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.4.0`):** `2,635` candidate records (`2,628` unique intellectual works and protocol specifications after merging `7` duplicate working-paper/conference editions) were screened under PRISMA-2020, excluding `24` out-of-scope records and `1,443` lower-priority per-pillar discovery-tail entries and admitting `1,161` domain prior-art `reference-record` files under a strict bijective score-to-tier partition (`304` `Tier S`, `747` `Tier A`, `109` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,187` total active records across Pillars `P01`–`P10`) while staging `634` verified primary full-text artifacts (`588` `%PDF-` PDFs, `32` protocol/code specs, `14` HTML snapshots) and `1,161` SHA-256 metadata snapshots locally in gitignored `literature/downloads/`.
- **Point-in-time `2023–2026` empirical dataset freeze and causal audit ([data](../data/README.md) `0.5.0`):** Six Draft 2020-12 table schemas (hardened with strict calendar-date, URI, non-null active-day hashrate, and `BIP-110` height/count boundary constraints), `21` positive/negative `ENG-036` [dataset fixtures](../data/fixtures/README.md), twelve canonical vintage snapshots (`2026-02-17T23:59:59Z` ex-ante `v1.2.0` cutoff vs. `2026-12-06T23:59:59Z` full evaluation vintage), and two SHA-256-pinned provenance manifests ([empirical-v1-cutoff-20260217-manifest.json](../data/empirical-v1-cutoff-20260217-manifest.json) and [empirical-m3-eval-20261206-manifest.json](../data/empirical-m3-eval-20261206-manifest.json)) are frozen and audit-verified across `731,152` programmatic assertions (`0` failures at `0729fba`) under `PSM-REQ-008`: `105` `src/pow.cpp` consensus epochs and `209,299` causally partitioned blocks (`769,787`–`979,085`), `1,436` daily `BTC-USD` and 10-constituent AI/HPC index observations (with exact `13:00 ET` early-close timestamps), `130` SEC EDGAR filings with point-in-time AI/HPC cohort transitions and causally stamped bivariate BTC/AI OLS betas across `9` listed miners (`96` ex-ante filings strictly excluding post-`2026-02-17` FY2025 `10-K`s), entity-consolidated pool HHI/strict-majority `NC_51` series and `19` historical `BIP-110` signaling windows prior to height `965,664` (peak `51/2016 = 2.53%` vs. `55.01%` threshold), `1,061` daily US Spot BTC ETF and CME futures basis/OI rows enforcing official CFTC holiday and Release `9147-25` shutdown-blackout disclosure timestamps, and `129` `MSTR` SEC treasury disclosures, `6` MSCI consultation events, and `1,436` synchronous equity-close `mNAV`/LTV rows.

The draft [M1 showcase](showcase/M1.html), bound to reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd`, is assembled and verified (`project-scaffolder showcase M1 --check` matched, `168` standard-set rules with `0` errors and `0` warnings), and the final `M1` acceptance reviews are underway.

### 1.3 Open review cycle

No open review cycle is currently pending in [reviews](../reviews/README.md). Both independent `M0` peer-review records (`review-20261206-01` and `review-20261206-02`, all `25/25` findings decided `accepted` and verified `done` in Git history prior to `v1.3.0`) were retired prior to the `v1.3.0` release tag in accordance with `DOC-036`. The draft [M1 showcase](showcase/M1.html) is assembled and verified against reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd`. The final `M1` architectural and mathematical/schema acceptance reviews of the audit-verified `literature/` (`0.3.0`) and `data/` (`0.5.0`) corpus are underway.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1`, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | **Current** since 2026-12-07 (target `v2.0.0`) | `1,161` prior-art records (`304` `Tier S`), `12` snapshots + `2` manifests + `21` fixtures verified at `0729fba`; draft [M1 showcase](showcase/M1.html) verified, acceptance reviews underway |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | 14-day gated delivery (`M2.1`–`M2.4`) of five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, bijective Sobol indices, and property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Complete the final `M1` architectural and mathematical/schema acceptance reviews across [literature](../literature/README.md) and [data](../data/README.md) against the assembled and verified draft [M1 showcase](showcase/M1.html) (reviewed revision `0729fba052cdf57a59dfc8eb3b2c28071ea7b4dd`), and obtain design-authority acceptance of `M1` in [acceptance.json](showcase/acceptance.json).
2. Execute `M2` Gates `M2.1`–`M2.4` (`powsec-core` and `powsec-cli` coupled simulation and bijective Sobol sensitivity suite) toward `v2.0.0`.
3. Run the `M3` out-of-sample February-vs.-December 2026 backtest and early-warning indicator evaluation toward `v2.1.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
