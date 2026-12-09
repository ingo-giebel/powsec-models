---
title: "Recent Developments in Econometric Modeling and Forecasting"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "li-2005-recent-developments-econometric"
---
# Recent Developments in Econometric Modeling and Forecasting

This record registers and evaluates *Recent Developments in Econometric Modeling and Forecasting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Li, G., Song, H., & Witt, S. F. (2005). *Recent Developments in Econometric Modeling and Forecasting*. Journal of Travel Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1177/0047287505276594).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "li-2005-recent-developments-econometric",
  "type": "article-journal",
  "title": "Recent Developments in Econometric Modeling and Forecasting",
  "author": [
    {
      "given": "Gang",
      "family": "Li"
    },
    {
      "given": "Haiyan",
      "family": "Song"
    },
    {
      "given": "Stephen F.",
      "family": "Witt"
    }
  ],
  "container-title": "Journal of Travel Research",
  "issued": {
    "date-parts": [
      [
        2005
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        7
      ]
    ]
  },
  "URL": "https://doi.org/10.1177/0047287505276594",
  "DOI": "10.1177/0047287505276594"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1177/0047287505276594`, OpenAlex `W2128130077`). Inspected abstract and bibliographic scope (587 characters of registry abstract text; `624` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1d058a116fba6ff274a09d9f81d739cd4e76c8a676b2e287085f47b9df3c4ec0`) are staged outside version control under gitignored `literature/downloads/metadata/li-2005-recent-developments-econometric.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
