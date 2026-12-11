---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.22.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-11"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models project status

This document shows at a glance where PoW Security Models stands: the latest release, the current milestone, the open review cycle, the status of every milestone from `M0` through `M5`, and the dependency-ordered next steps; [MILESTONES](MILESTONES.md) owns the delivery plan.

## 1. Current baseline

Subsections 1.1 to 1.4 keep apart the latest release, the current milestone, the open review cycle, and the status of every milestone.

### 1.1 Latest release

The latest tagged release is `v1.3.0` (December 7, 2026), delivering Milestone `M0` accepted by the design authority at reviewed revision `a918d7fa04c4992e9c1f6f33ec37598ba6c134e8` ([acceptance.json](showcase/acceptance.json), [M0 showcase](showcase/M0.html)): migration from `trunk` to `main` under Project Scaffolder `2.0.1` (`rust`, `shell`, `MIT`), SHA-256-verified archival preservation of the February 17, 2026 `v1.2.0` (`dc836b1`, preprint `DOI: 10.5281/zenodo.18675186`, concept `DOI: 10.5281/zenodo.18673975`) baseline under [legacy](../legacy/README.md) ([PROVENANCE](../legacy/PROVENANCE.md) `0.2.0`), the initial `powsec-core` safe-Rust schedule crate (`14/14` unit tests, `100.00%` coverage), [BINDING-REQUIREMENTS](../BINDING-REQUIREMENTS.md) (`0.4.0`, `PSM-REQ-001` to `PSM-REQ-008`), [CONCEPT](../concept/CONCEPT.md) (`0.6.1` at release, now `0.6.2`), [SCENARIO-CONTRACT](../concept/SCENARIO-CONTRACT.md) (`0.5.1`, `171` parameters), [scenario.schema.json](../configuration/scenario.schema.json) (`0.5.0`) with [baseline-bitcoin-2026.json](../configuration/baseline-bitcoin-2026.json) and `11` `ENG-036` [fixtures](../configuration/fixtures/README.md), and the expanded visual [VISION.html](../VISION.html).

### 1.2 Current milestone

The current milestone is `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*), started on December 7, 2026, targeting release `v2.0.0`. Both primary implementation waves of `M1` are delivered on `main`, and acceptance-review remediation is now underway:

- **Scientific prior-art evaluation ([literature](../literature/README.md) `0.4.0`, [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.5.0`, acceptance-review remediation complete):** `2,635` candidate records (`2,628` unique intellectual works and protocol specifications after merging `7` duplicate working-paper/conference editions) were screened under PRISMA-2020, excluding `24` out-of-scope records and `1,443` lower-priority per-pillar discovery-tail entries under the documented lexicographic admission tuple `(curated_anchor, primary_fulltext_available_at_screening, composite_score, cited_by_count)` and admitting `1,161` domain prior-art `reference-record` files under a strict bijective score-to-tier partition (`304` `Tier S`, `747` `Tier A`, `109` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,187` total active records across Pillars `P01`–`P10`), with `47` bespoke `Source-specific methodological boundary` annotations across normative specifications, consensus code, regulatory orders, and standards alongside `1,114` explicitly labeled `Pillar methodological boundary` entries, while staging `624` verified primary full-text artifacts (`588` `%PDF-` PDFs, `33` protocol/code specs including upstream `bip-0054.md`, and `3` complete full-text HTML primary documents after reclassifying `11` publisher landing/challenge HTML shells to metadata-only) and `1,161` SHA-256 metadata snapshots locally in gitignored `literature/downloads/`.
- **Point-in-time `2023–2026` empirical dataset freeze and causal audit ([data](../data/README.md) `0.5.0`, scheduled for `0.6.0` acceptance-review remediation next):** Six Draft 2020-12 table schemas, `21` positive/negative `ENG-036` [dataset fixtures](../data/fixtures/README.md), twelve canonical vintage snapshots (`2026-02-17T23:59:59Z` ex-ante `v1.2.0` cutoff vs. `2026-12-06T23:59:59Z` full evaluation vintage), and two SHA-256-pinned provenance manifests ([empirical-v1-cutoff-20260217-manifest.json](../data/empirical-v1-cutoff-20260217-manifest.json) and [empirical-m3-eval-20261206-manifest.json](../data/empirical-m3-eval-20261206-manifest.json)) cover `105` `src/pow.cpp` consensus epochs (`104` unique completed retarget transitions; `83` ex-ante) and `209,299` causally partitioned blocks (`769,787`–`979,085`), `1,436` daily `BTC-USD` and 10-constituent AI/HPC index observations (with exact `13:00 ET` timestamps across `9` unique US equity early-close sessions, `8` ex-ante), `130` SEC EDGAR filings across `9` listed miners (`96` ex-ante filings), entity-consolidated pool HHI/strict-majority `NC_51` series and `19` historical `BIP-110` windows (`epochs 460–478`), `1,061` daily US Spot BTC ETF and CME futures rows, and `129` `MSTR` SEC treasury disclosures, `6` corporate-treasury index events (`5` MSCI + `1` Nasdaq-100; `2` MSCI + `1` Nasdaq-100 ex-ante), and `1,436` daily valuation rows (`985` open US equity sessions with synchronous equity-close `mNAV`/`LTV` marks and `451` closed-equity days with UTC-EOD debt/BTC `LTV` only). The Table 4 remediation draft has been checked against linked block headers and the revised schema in both cutoffs. It distinguishes BIP-110 optional signaling, mandatory signaling, and lock-in; in epoch 477 the most-work chain signaled in `0/2016` blocks and fails the mandatory rule. It also distinguishes DATUM from Stratum V2 Job Declaration and labels miner-template shares as assumptions, not measurements. The paired Table 1 draft was checked against exact block-height fee sums, per-block feerate medians, compact targets, and linked boundary headers in both cutoffs. The draft uses the running-maximum header time for both epoch and signaling-window availability, rather than a terminal header time that can move backward. Both Table 5 draft vintages now gate the December 23, 2025 CFTC report on its December 31 portal publication, mark CME basis at the CME crypto settlement time (not necessarily the equity close), distinguish missing expiry-roll prices from dates with no separate settlement, and retain extreme observed basis values. The Table 3 draft reconciles BTC held on hand and aggregate financial debt against SEC filing text for all `130` filings (`96` ex-ante). In the [CleanSpark June 2026 10-Q](https://www.sec.gov/Archives/edgar/data/827876/000119312526338382/clsk-20260630.htm), `12,205` BTC on hand is distinct from `1,719` BTC reported as a collateral receivable; the debt carrying amount is `$1,782,364,000`, including the current portion. Operating hashrate is unavailable in both vintages; forecast scores requiring it cannot be computed from this freeze. The Table 6 holdings draft now gates filings on SEC acceptance and then chooses the most recent BTC holdings observation. The replay confirmed all `129` filed balances and dates and corrected gross `mNAV` on `12` sessions and net `LTV` on `18` days in the evaluation vintage (`4` and `6` in the ex-ante vintage). In all three flagged same-day filing pairs, the later 10-Q reports an older balance and cannot replace the newer 8-K observation. The Table 6 index draft ties all six events to their provider notices. The five MSCI notices use the provider’s published UTC minutes, including `2026-11-11T22:23:00Z` for the final impact list. MSCI’s November review lists Strategy Class A for deletion at the November 30 close; the `$2.8 billion` passive equity outflow is a scenario assumption, not observed flow. Consultations and the January decision not to proceed with the proposed exclusion have no effective rebalance. The Table 6 sales draft checks all `129` filings and retains six disclosed sale windows from five 8-Ks, keyed to SEC acceptance (`1` window in the ex-ante vintage, before the daily sample). The [July 6, 2026 8-K](https://www.sec.gov/Archives/edgar/data/1050446/000119312526295586/mstr-20260706.htm), accepted at `12:00:15Z`, reports `1,363 BTC` sold June 29–30 and `2,225 BTC` sold July 1–5. The Q2 roll-forward agrees with the 8-K total of `1,395 BTC`; the Q3 10-Q reports `5,552 BTC` versus `5,553 BTC` summed from the 8-Ks. The draft preserves the amounts as reported without adjusting either source. The draft does not spread those totals across individual days; daily sale outcomes and scores that require them remain unavailable. The published `0.5.0` snapshots, checksum pins, and [M1 showcase](showcase/M1.html) binding are unchanged pending integration.

### 1.3 Open review cycle

No open review record is pending in [reviews](../reviews/README.md) (`M0` peer-review records `review-20261206-01` and `review-20261206-02` were retired prior to `v1.3.0` per `DOC-036`). Independent architectural and mathematical/schema acceptance reviews of `M1` (`0729fba` + draft [M1 showcase](showcase/M1.html)) returned targeted remediation findings: the prior-art corpus and specification slice (`literature/` `0.4.0`, `concept/PRIOR-ART-EVALUATION.md` `0.5.0`, `concept/CONCEPT.md` `0.6.2`) is now remediated on `main`, and the empirical dataset and showcase slice (`data/` `0.6.0` + `docs/showcase/M1.html` re-bind) remains in progress ahead of delta re-review.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1`, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | **Current** since 2026-12-07 (target `v2.0.0`) | `1,161` prior-art records (`304` `Tier S`, `624` verified primary artifacts) remediated (`0.4.0`); `data/` `0.6.0` & [M1 showcase](showcase/M1.html) remediation underway |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | 14-day gated delivery (`M2.1`–`M2.4`) of five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, bijective Sobol indices, and property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Integrate the verified Table 1, 3, 4, 5, and 6 drafts into [data](../data/README.md) `0.6.0`, re-pin both vintages, and run independent causal regressions. Then re-bind and re-verify the draft [M1 showcase](showcase/M1.html), pass delta acceptance re-reviews, and obtain design-authority acceptance of `M1` in [acceptance.json](showcase/acceptance.json).
2. Execute `M2` Gates `M2.1`–`M2.4` (`powsec-core` and `powsec-cli` coupled simulation and bijective Sobol sensitivity suite) toward `v2.0.0`.
3. Run the `M3` out-of-sample February-vs.-December 2026 backtest and early-warning indicator evaluation toward `v2.1.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
