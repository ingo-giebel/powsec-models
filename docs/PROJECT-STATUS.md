---
title: "PoW Security Models project status"
document_type: "operations-guide"
status: "current"
version: "0.36.0"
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

### 1.2 Current milestone

The current milestone is `M1` (*Prior-art evaluation and dataset freeze `2023–2026`*), started on December 7, 2026, targeting release `v2.0.0`. Both primary implementation waves and the revisions responding to the first review are on `main`. The architectural re-review flagged Table 4 filtering-policy provenance. Both empirical vintages now omit the unsupported field, the draft showcase reflects the correction, and both exact-revision re-reviews have been requested. Both approvals are required before seeking design-authority acceptance:

- **Scientific prior-art evaluation ([literature](../literature/README.md) `0.4.0`, [PRIOR-ART-EVALUATION](../concept/PRIOR-ART-EVALUATION.md) `0.5.1`, screening provenance clarified):** `2,635` candidate records (`2,628` unique intellectual works and protocol specifications after merging `7` duplicate working-paper/conference editions) were screened under PRISMA-2020, excluding `24` out-of-scope records and `1,443` other candidates and admitting `1,161` domain prior-art `reference-record` files under a strict bijective score-to-tier partition (`304` `Tier S`, `747` `Tier A`, `109` `Tier B`, `1` `Tier C`, bringing `literature/` to `1,187` total active records across Pillars `P01`–`P10`), with `47` bespoke `Source-specific methodological boundary` annotations across normative specifications, consensus code, regulatory orders, and standards alongside `1,114` explicitly labeled `Pillar methodological boundary` entries, while staging `624` verified primary full-text artifacts (`588` `%PDF-` PDFs, `33` protocol/code specs including upstream `bip-0054.md`, and `3` complete full-text HTML primary documents after reclassifying `11` publisher landing/challenge HTML shells to metadata-only) and `1,161` SHA-256 metadata snapshots locally in gitignored `literature/downloads/`.
- **Point-in-time `2023–2026` empirical dataset freeze ([data](../data/README.md) `0.8.0`, integrated on `main`):** The February 17 ex-ante and December 6 evaluation cutoffs are unchanged. The two revised [ex-ante](../data/empirical-v1-cutoff-20260217-manifest.json) and [evaluation](../data/empirical-m3-eval-20261206-manifest.json) manifests pin twelve snapshots; the original draft and digests remain linked in the [data README](../data/README.md#3-frozen-m1-dataset-checksum-inventory) checksum inventory. The freeze contains six table schemas and 21 registered fixtures. Table 1 covers `105` consensus epochs (`104` completed retarget transitions; `83` ex-ante) and `209,299` causally partitioned blocks, with exact height-bounded fees, compact targets, and linked boundary hashes. Table 2 is unchanged (`1,436` daily BTC and AI/HPC observations; `9` unique equity early closes, `8` ex-ante). Table 3 reconciles all `130` filings (`96` ex-ante) and separates BTC held on hand from collateral receivables; listed-miner operating hashrate is unavailable. Table 4 records `19` BIP-110 windows (`4` ex-ante) and preserves the pool concentration series. Dated OCEAN DATUM capability is distinct from Stratum V2 Job Declaration; there is no measured template uptake in either vintage. The most-work chain signaled in `0/2016` blocks during the mandatory epoch `477` and fails the specified BIP-110 rule. Table 5 uses actual CFTC publication and CME crypto settlement times, retains valid extreme basis values, and identifies missing expiry-roll prices separately from dates without settlement. Table 6 contains `129` filings, `5` MSCI notices and `1` Nasdaq-100 notice, and `1,436` daily valuation rows (`985` equity sessions and `451` closed-equity days). Holdings are selected by observation date after gating on SEC acceptance; six reported sale windows are retained without allocating any amount to daily outcomes. Daily sale scores and scores requiring listed-miner operating hashrate remain unavailable. The draft [M1 showcase](showcase/M1.html) is bound to `4606463d4a386360f42d27e2a2c947a41cb7ad9f`. All 15 inventory entries match that revision, including the two re-pinned Table 4 snapshots. The draft distinguishes an operator’s default policy from alternative or miner-built templates and from any measured filtering share. The showcase remains draft; the revised evidence has not been accepted.

### 1.3 Open review cycle

No open review record is filed in [reviews](../reviews/README.md) (`M0` peer-review records were retired before `v1.3.0` per `DOC-036`). Both independent `M1` delta reviews returned **changes requested** on the corrected data at [`23797b9`](https://github.com/IngoGiebel/powsec-models/commit/23797b910b63d4e66ec72a62752f8613b858ee50) and draft showcase at [`589a4b9`](https://github.com/IngoGiebel/powsec-models/commit/589a4b9fcf632c79b16b0e9cabbd0d9908664221). Both reproduced the checksum inventory and validated the snapshots against their schemas. The earlier substantive data findings were resolved. The delta findings are tracked below:

- **ETF asset estimates (verified in re-review):** The first `29` equity sessions in both vintages now retain the observed net flows and leave estimated AUM null. The GBTC balance becomes eligible at SEC acceptance (`2024-02-23T14:11:14Z`); the first eligible daily row is February 23. The two Table 5 snapshots and empirical manifest digests were updated without changing cutoffs, net flows, CFTC open interest, or CME basis.
- **Pool template capability (verified in re-review):** Table 4 admits OCEAN DATUM capability starting October 19, 2024, the first complete UTC day after the cited public gateway release. The evidence does not establish actual usage on any block. Braiins Pool Job Declaration is unverified and left null, as are all other unmatched protocols. Removed unsupported uptake shares from both empirical vintages. Future uptake inputs must be explicit, protocol-specific scenario assumptions. Both Table 4 snapshots and their manifest pins changed; the cutoffs, pool counts, concentration measures, and signaling windows did not.
- **Prior-art screening (verified in re-review):** The methodology now documents that consolidation retained previously registered records and included targeted additions outside the discovery rank test. All `1,161` admitted keys match the register. A check against the archived inputs found `40` admitted non-anchors ranked beyond `128`; the final log records the decisions but not the complete reasons for exceptions. The methodology no longer claims exact reproduction of historical admission.

The remaining nonblocking findings have a disposition. The latest mathematical/schema review also verified the CME denominator and fixture disposition:

- **BIP-110 validation:** Both frozen window sets were checked for signaling-share arithmetic and validity after a failed mandatory window. Gate M2.1 carries the production loader checks and additional registered signaling/capability negative fixtures, including regression cases for the two invariants that schema validation alone cannot enforce.
- **Consensus inputs and provenance:** Table 1 specifies `nbits` as authoritative, documents the precision limit of derived `difficulty`, and identifies both missing Blockchair heights and the header checks for their fallback rows. Snapshot bytes and pins are unchanged.
- **Schema compatibility:** Table consumers must match the exact contract at the pinned revision; the URN family suffix or 0.x version increment alone does not establish compatibility. Gate M2.1 carries automated compatibility checks for the loader. No schema identifiers or versions changed in this documentation revision.
- **Protocol and CME descriptions:** Sixteen pool-protocol and activation records, including BIP-110 and DATUM, now state the relevance of the specification or release without attributing quantitative findings to it. The data and fixture guides distinguish priced observations from unarchived settlement sessions. The refreshed draft reports `502/527` ex-ante and `695/729` evaluation observed basis marks, states Table 4 schema and loader limits, and distinguishes automated checks from peer approval.

`M1` remains in progress. On December 12, 2026, independent architectural and mathematical/schema re-reviews were requested for the corrected evidence at [`2c61711`](https://github.com/IngoGiebel/powsec-models/commit/2c61711ed5918cd921d50b746f402a8d067d7971) and the draft showcase at [`2f9328b`](https://github.com/IngoGiebel/powsec-models/commit/2f9328bf0fdb5e1ba324f9ccc1b617e00ae17be6).

The mathematical/schema reviewer **approved** that pair with no open findings. The architectural reviewer returned **changes requested** with one blocking finding and two nonblocking follow-ups. Both verified the 15 inventory entries. The approval applies to the cited revisions only. The architecture review reported these remaining findings:

- **Table 4 filtering-policy provenance (corrected, re-review requested).** The previous contract marked all OCEAN rows true beginning December 3, 2023, and all other pools false. A contemporaneous announcement and archived operator documentation establish a choice of templates by late December, not the asserted onset or a daily filtering series. Schema `0.4.0` removes the flag from both vintages. Scenario assumptions are unchanged and must not be used as empirical defaults.
- **Nonblocking follow-ups:** Put the deferred dataset cross-record checks and exact schema-version check in the Gate M2.1 definition. Correct the Table 1 schema description of derived difficulty and the relevance wording in two pool protocol records.

Only the Table 4 snapshots and their empirical manifest pins changed; the cutoffs, attribution counts, concentration measures, protocol capability, and signaling windows did not. The draft showcase now binds the corrected evidence. On December 13, 2026, independent architectural and mathematical/schema re-reviews were requested for the corrected evidence at [`4606463`](https://github.com/IngoGiebel/powsec-models/commit/4606463d4a386360f42d27e2a2c947a41cb7ad9f) and the refreshed draft showcase at [`9628785`](https://github.com/IngoGiebel/powsec-models/commit/9628785a7bdd13f3968270647bff67b8b752dd8f). Both verdicts are pending; the acceptance registry and release are unchanged.

### 1.4 Milestone status

Table 1 gives the status of every milestone of [MILESTONES](MILESTONES.md).

**Table 1.** Milestone status. `Milestone` names the milestone, `Status and release` states its state, date, and release target, and `Delivered or planned scope` summarizes the result.

| Milestone | Status and release | Delivered or planned scope |
|---|---|---|
| M0 Repository normalization, architecture, and requirements | Released 2026-12-07 (`v1.3.0`) | `trunk` -> `main`, Scaffolder `2.0.1`, `legacy/` `v1.2.0`, `powsec-core` (`14/14` tests), `CONCEPT` `0.6.1` at release, `SCENARIO-CONTRACT` `0.5.1`, schema `0.5.0` + `11` fixtures, `VISION.html`, accepted [M0 showcase](showcase/M0.html) |
| M1 Prior-art evaluation and dataset freeze (`2023–2026`) | **Current** since 2026-12-07 (target `v2.0.0`) | `1,161` prior-art records; `data/` `0.8.0` and draft [M1 showcase](showcase/M1.html) published; filtering flag removed and draft refreshed; both re-reviews requested |
| M2 Coupled Rust simulation engine and sensitivity suite | Planned (target `v2.0.0`) | 14-day gated delivery (`M2.1`–`M2.4`) of five coupled engines in `powsec-core` + `powsec-cli`, zero magic constants, `ChaCha` Monte Carlo, bijective Sobol indices, and property/mutation tests |
| M3 February-vs.-December 2026 ex-post backtest and early-warning indicators | Planned (target `v2.1.0`) | Head-to-head out-of-sample backtest of frozen `v1.2.0` vs. `v2.0.0` on Feb–Dec 2026 realizations and early-warning indicator validation |
| M4 Follow-up research paper, adversarial review, and Zenodo/arXiv release | Planned (target `v2.1.0`) | Standalone follow-up manuscript and vector figures in `paper/`, adversarial scientific review, and new Zenodo/arXiv DOI |
| M5 Technical community series and synthesis | Planned (post-`v2.1.0`) | Multi-part technical post series addressing February 2026 community feedback and presenting the `v2.1.0` backtest and Rust suite |

## 2. Next steps

The immediate priorities follow in dependency order:

1. Collect both exact-revision verdicts on the corrected evidence and refreshed draft [M1 showcase](showcase/M1.html). Resolve any new findings and obtain both approvals before seeking design-authority acceptance of `M1`.
2. Execute `M2` Gates `M2.1`–`M2.4` (`powsec-core` and `powsec-cli` coupled simulation and bijective Sobol sensitivity suite) toward `v2.0.0`.
3. Run the `M3` out-of-sample February-vs.-December 2026 backtest and early-warning indicator evaluation toward `v2.1.0`.

## 3. Open items

The project open-item register in [open-items](../open-items/README.md) currently holds `0` open items (`0` register problems).
