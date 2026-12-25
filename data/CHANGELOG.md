---
title: "PoW Security Models data changelog"
document_type: "changelog"
status: "current"
version: "0.10.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-25"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models data changelog

This changelog records intentional changes in `data` and their consequences.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/README.md"
breaking: false
```

Updates the four historical repository tree links in [README](README.md) to the current `github.com/ingo-giebel/powsec-models` account path; all dataset JSON payloads, schemas, fixtures, and SHA-256 manifests remain byte-identical.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/btc-spot-and-ai-index-daily-2023-2026-r2.json"
  - "data/public-miners-filings-2023-2026-r2.json"
  - "data/empirical-m3-eval-20261206-r2-manifest.json"
breaking: false
```

Adds revision `r2` of the evaluation vintage. It replaces the wrong Bitcoin bar of November 13, 2026 (close and low `64,113.26 USD`) with the bar Coinbase reports now (close `68,236.54`, low `67,555.00`), which Bitstamp confirms. Two log returns, the USD volume of the day and the nine miner betas follow. The accepted files, both cutoffs and the ex-ante vintage are unchanged. The README gives the cause, every changed field and the comparison of all other days.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/README.md"
  - "data/cftc-cot-releases.schema.json"
  - "data/cftc-cot-releases-2023-20260217.json"
  - "data/cftc-cot-releases-2023-2026.json"
  - "data/empirical-cftc-cot-v1-cutoff-20260217-manifest.json"
  - "data/empirical-cftc-cot-m3-eval-20261206-manifest.json"
  - "data/fixtures/"
breaking: false
```

Adds separately identified Milestone `M3` supplemental CFTC Commitments of Traders futures-only (`133741` + `133742`) release-evidence snapshots, Draft 2020-12 schema (`0.1.0`), `ENG-036` polarity fixtures, and SHA-256 provenance manifests (`115` ex-ante reports through `2026-02-10` and `157` evaluation reports through `2026-12-01` with millisecond portal publication timestamps) while keeping all `15` frozen `M1` manifests and snapshots byte-identical.

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/btc-consensus-epochs.schema.json"
  - "data/fixtures/"
breaking: false
```

Clarifies in `data/btc-consensus-epochs.schema.json` that `difficulty` is a derived floating-point ratio computed from authoritative compact target `nbits`, records the Table 4 `0.4.0` fixture migration in `data/fixtures/CHANGELOG.md`, and registers two `0.4.0` Table 4 negative control fixtures without changing any frozen `M1` dataset snapshot or SHA-256 manifest pin (`OI-20261213-01`).

## CHG-20261212-002

```yaml
id: "CHG-20261212-002"
date: "2026-12-12"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/mining-pools-and-bip110.schema.json"
  - "data/mining-pools-and-bip110-2023-2026.json"
  - "data/mining-pools-and-bip110-2023-20260217.json"
  - "data/empirical-m3-eval-20261206-manifest.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/fixtures/"
breaking: true
```

Removes the unsupported daily filtering flag from both Table 4 vintages. The new schema rejects the retired field. Re-pins only Table 4 in each empirical manifest without changing either cutoff or any retained observation.

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/README.md"
  - "data/fixtures/"
breaking: false
```

Documents compact-target authority, the two block-source gaps, pinned schema compatibility, BIP-110 validation limits, and CME observed versus unarchived counts. Does not change frozen snapshots, schemas, cutoffs, or manifests.

## CHG-20261211-003

```yaml
id: "CHG-20261211-003"
date: "2026-12-11"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/mining-pools-and-bip110.schema.json"
  - "data/mining-pools-and-bip110-2023-2026.json"
  - "data/mining-pools-and-bip110-2023-20260217.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/empirical-m3-eval-20261206-manifest.json"
breaking: true
```

Pins Table 4 schema `0.3.0` and both corrected vintages. Dates OCEAN DATUM capability conservatively from its first public gateway beta release, leaves unsupported capability unknown, and removes undocumented uptake shares. Block counts, entity concentration, signaling windows, and cutoffs did not change.

## CHG-20261211-002

```yaml
id: "CHG-20261211-002"
date: "2026-12-11"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/etf-and-cme-flows.schema.json"
  - "data/etf-and-cme-flows-2024-20260217.json"
  - "data/etf-and-cme-flows-2024-2026.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/empirical-m3-eval-20261206-manifest.json"
breaking: true
```

Table 5 schema `0.3.0` allows unavailable AUM on an open equity session with observed flows. Both vintages gate estimates on the GBTC filing acceptance and re-pin only the changed Table 5 bytes. Neither cutoff changed.

## CHG-20261211-001

```yaml
id: "CHG-20261211-001"
date: "2026-12-11"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/empirical-m3-eval-20261206-manifest.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/fixtures"
breaking: true
```

Integrates the corrected Table 1, 3, 4, 5, and 6 snapshots, schemas, and fixtures before M1 acceptance. Re-pins both empirical manifests and their checksum inventory without changing either cutoff. Table 2 and the synthetic manifest are unchanged. The prior draft remains available by revision. The revised table schemas change the draft field contracts.

## CHG-20261208-002

```yaml
id: "CHG-20261208-002"
date: "2026-12-08"
author: "Ingo Giebel"
category: "fix"
scope:
  - "data/README.md"
  - "data/btc-consensus-epochs.schema.json"
  - "data/btc-spot-and-ai-index-daily.schema.json"
  - "data/corporate-treasuries-mnav.schema.json"
  - "data/dataset-manifest.schema.json"
  - "data/etf-and-cme-flows.schema.json"
  - "data/mining-pools-and-bip110.schema.json"
  - "data/public-miners-filings.schema.json"
  - "data/btc-spot-and-ai-index-daily-2023-2026.json"
  - "data/btc-spot-and-ai-index-daily-2023-20260217.json"
  - "data/corporate-treasuries-mnav-2023-2026.json"
  - "data/corporate-treasuries-mnav-2023-20260217.json"
  - "data/empirical-m3-eval-20261206-manifest.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/etf-and-cme-flows-2024-2026.json"
  - "data/etf-and-cme-flows-2024-20260217.json"
  - "data/mining-pools-and-bip110-2023-2026.json"
  - "data/mining-pools-and-bip110-2023-20260217.json"
  - "data/public-miners-filings-2023-2026.json"
  - "data/public-miners-filings-2023-20260217.json"
breaking: false
```

Corrected both M1 data vintages before milestone acceptance. Table 5 now uses the official CFTC holiday-adjusted and post-shutdown release calendar. Tables 2, 3, and 6 use actual NYSE/NASDAQ close timestamps, including early closes. Table 6 values BTC at the synchronous Coinbase hourly candle open on equity sessions and dates the MSCI consultation to its opening. Table 3 labels AI/HPC cohort membership at filing acceptance and dates each beta to the latest input used. Table 4 uses the exact terminal block header timestamp for each signaling window and documents the strict majority definition of `NC_51`.

Tightened Gregorian date and UTC timestamp validation, manifest source URIs, observed daily chain metrics, and BIP-110 signaling bounds. Both empirical manifests now include the carried predecessor header in the consensus input window; refreshed all checksum pins in Table 2. The seven valid and fourteen single-violation invalid fixtures remain unchanged.

## CHG-20261208-001

```yaml
id: "CHG-20261208-001"
date: "2026-12-08"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/README.md"
  - "data/btc-consensus-epochs.schema.json"
  - "data/btc-consensus-epochs-2023-20260217.json"
  - "data/btc-consensus-epochs-2023-2026.json"
  - "data/btc-spot-and-ai-index-daily.schema.json"
  - "data/btc-spot-and-ai-index-daily-2023-20260217.json"
  - "data/btc-spot-and-ai-index-daily-2023-2026.json"
  - "data/public-miners-filings.schema.json"
  - "data/public-miners-filings-2023-20260217.json"
  - "data/public-miners-filings-2023-2026.json"
  - "data/mining-pools-and-bip110.schema.json"
  - "data/mining-pools-and-bip110-2023-20260217.json"
  - "data/mining-pools-and-bip110-2023-2026.json"
  - "data/etf-and-cme-flows.schema.json"
  - "data/etf-and-cme-flows-2024-20260217.json"
  - "data/etf-and-cme-flows-2024-2026.json"
  - "data/corporate-treasuries-mnav.schema.json"
  - "data/corporate-treasuries-mnav-2023-20260217.json"
  - "data/corporate-treasuries-mnav-2023-2026.json"
  - "data/empirical-v1-cutoff-20260217-manifest.json"
  - "data/empirical-m3-eval-20261206-manifest.json"
  - "data/fixtures"
breaking: false
```

Froze and SHA-256-pinned the Milestone `M1` `2023–2026` point-in-time empirical calibration and evaluation corpus (`PSM-REQ-008`): six Draft 2020-12 dataset table schemas, twelve canonical vintage snapshots (`2026-02-17T23:59:59Z` ex-ante vs. `2026-12-06T23:59:59Z` ex-post across `209,299` causal mainnet blocks, `130` listed miner SEC EDGAR filings and bivariate BTC/AI OLS betas, `19` historical `BIP-110` signaling windows prior to height `965,664`, `1,061` daily Spot ETF/CME rows, and `129` `MSTR` SEC treasury disclosures plus `6` MSCI index events), two provenance manifests (`empirical-v1-cutoff-20260217-manifest.json` and `empirical-m3-eval-20261206-manifest.json`), `21` positive/negative `ENG-036` fixtures in `data/fixtures/`, and `data/README.md` (`0.4.0`).

## CHG-20261206-003

```yaml
id: "CHG-20261206-003"
date: "2026-12-06"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/dataset-manifest.schema.json"
  - "data/synthetic-baseline-manifest.json"
  - "data/README.md"
breaking: false
```

Added Draft 2020-12 `data/dataset-manifest.schema.json` (`$id: "urn:powsec-models:schema:dataset-manifest:1"`) enforcing `synthetic` (`sources: []`) vs. `empirical` (`sources.minItems: 1`) manifest structure, added `data/synthetic-baseline-manifest.json`, and updated `data/README.md` (`0.3.0`) Table 1 and Section 2 (`PSM-REQ-008` zero unpinned sentinel exceptions).

## CHG-20261206-002

```yaml
id: "CHG-20261206-002"
date: "2026-12-06"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/README.md"
breaking: false
```

Added Section 2 (`Point-in-time vintage, provenance, and revision policy`) to `data/README.md` (`0.2.0`), requiring `as_of_utc` release timestamps, SHA-256 manifest pinning, explicit `null`/gap flags without silent forward-fill, and immutable vintage revisions for `M1` datasets (`review-20261206-01` `F-13`).

## CHG-20261206-001

```yaml
id: "CHG-20261206-001"
date: "2026-12-06"
author: "Ingo Giebel"
category: "structure"
scope:
  - "data"
breaking: false
```

Initialized the `data/` content area for `M1` empirical calibration and backtest snapshots.
