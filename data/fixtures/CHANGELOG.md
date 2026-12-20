---
title: "PoW Security Models empirical dataset schema fixtures changelog"
document_type: "changelog"
status: "current"
version: "0.5.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-20"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models empirical dataset schema fixtures changelog

This changelog records intentional changes in `data/fixtures/` and their consequences for Draft 2020-12 empirical dataset contract verification under `ENG-036`.

## CHG-20261220-001

```yaml
id: "CHG-20261220-001"
date: "2026-12-20"
author: "Ingo Giebel"
category: "test"
scope:
  - "data/fixtures/README.md"
  - "data/fixtures/invalid-cftc-cot-releases-null-change-with-previous-date.json"
  - "data/fixtures/invalid-cftc-cot-releases-whole-second-portal-timestamp.json"
  - "data/fixtures/valid-cftc-cot-releases.json"
breaking: false
```

Adds one positive and two single-violation negative Draft 2020-12 validation fixtures for `data/cftc-cot-releases.schema.json` (`0.1.0`) under `ENG-036`.

## CHG-20261213-001

```yaml
id: "CHG-20261213-001"
date: "2026-12-13"
author: "Ingo Giebel"
category: "test"
scope:
  - "data/fixtures/README.md"
  - "data/fixtures/invalid-mining-pools-and-bip110-no-majority-with-nc51.json"
  - "data/fixtures/invalid-mining-pools-and-bip110-retired-filter-flag.json"
  - "data/fixtures/invalid-mining-pools-and-bip110-stale-schema-version.json"
  - "data/fixtures/invalid-mining-pools-and-bip110-trailing-newline-slug.json"
  - "data/fixtures/valid-mining-pools-and-bip110.json"
breaking: false
```

Records the Table 4 schema `0.4.0` migration of `valid-mining-pools-and-bip110.json`, `invalid-mining-pools-and-bip110-no-majority-with-nc51.json`, and `invalid-mining-pools-and-bip110-trailing-newline-slug.json` (removing the unsupported `pre_activation_filters_inscriptions` field while preserving each negative fixture's single violation), and adds single-violation `0.4.0` negative control fixtures rejecting the retired filtering flag and a stale `"0.3.0"` `schema_version` (`OI-20261213-01`).

## CHG-20261212-001

```yaml
id: "CHG-20261212-001"
date: "2026-12-12"
author: "Ingo Giebel"
category: "docs"
scope:
  - "data/fixtures/README.md"
  - "data/fixtures/valid-etf-and-cme-flows.json"
breaking: false
```

Clarifies CME settlement observation status and basis nullability without changing the positive or negative fixture cases.

## CHG-20261211-002

```yaml
id: "CHG-20261211-002"
date: "2026-12-11"
author: "Ingo Giebel"
category: "test"
scope:
  - "data/fixtures/invalid-mining-pools-and-bip110-no-majority-with-nc51.json"
  - "data/fixtures/invalid-mining-pools-and-bip110-trailing-newline-slug.json"
  - "data/fixtures/valid-mining-pools-and-bip110.json"
breaking: true
```

Migrates all three Table 4 fixtures to schema `0.3.0`. The valid fixture demonstrates dated DATUM capability and unknown protocols without an assumed share; both negative fixtures retain their original single violations.

## CHG-20261211-001

```yaml
id: "CHG-20261211-001"
date: "2026-12-11"
author: "Ingo Giebel"
category: "test"
scope:
  - "data/fixtures"
breaking: false
```

Tests that a session with numeric ETF flows and null estimated AUM is valid. Updates the Table 5 fixtures to schema `0.3.0` and retains both negative cases.

## CHG-20261207-001

```yaml
id: "CHG-20261207-001"
date: "2026-12-07"
author: "Ingo Giebel"
category: "feature"
scope:
  - "data/fixtures"
breaking: false
```

Initialized the Milestone `M1` positive and negative Draft 2020-12 schema fixture suite (`7` valid and `14` single-violation negative URN-bound fixtures) covering `data/dataset-manifest.schema.json` and the six canonical `M1` empirical table schemas (`btc-consensus-epochs`, `btc-spot-and-ai-index-daily`, `public-miners-filings`, `mining-pools-and-bip110`, `etf-and-cme-flows`, and `corporate-treasuries-mnav`) under `ENG-036`.
