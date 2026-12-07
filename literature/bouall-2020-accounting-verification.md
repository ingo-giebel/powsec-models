---
title: "Accounting for Representativeness in the Verification of Ensemble Precipitation Forecasts"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bouall-2020-accounting-verification"
---
# Accounting for Representativeness in the Verification of Ensemble Precipitation Forecasts

This record registers and evaluates *Accounting for Representativeness in the Verification of Ensemble Precipitation Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bouallègue, Z. B., Haiden, T., Weber, N. J., Hamill, T. M., & Richardson, D. S. (2020). *Accounting for Representativeness in the Verification of Ensemble Precipitation Forecasts*. Monthly Weather Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/mwr-d-19-0323.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bouall-2020-accounting-verification",
  "type": "article-journal",
  "title": "Accounting for Representativeness in the Verification of Ensemble Precipitation Forecasts",
  "author": [
    {
      "given": "Zied Ben",
      "family": "Bouall\u00e8gue"
    },
    {
      "given": "Thomas",
      "family": "Haiden"
    },
    {
      "given": "Nicholas J.",
      "family": "Weber"
    },
    {
      "given": "Thomas M.",
      "family": "Hamill"
    },
    {
      "given": "David S.",
      "family": "Richardson"
    }
  ],
  "container-title": "Monthly Weather Review",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1175/mwr-d-19-0323.1",
  "DOI": "10.1175/mwr-d-19-0323.1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/mwr-d-19-0323.1`, OpenAlex `W3008975580`). Inspected abstract and bibliographic scope (1185 characters of registry abstract text; `40` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d8daaf6af6f98274ab1a00b8a1528986df1ff1a0b16619a7eed37c339ba79a7d`) are staged outside version control under gitignored `literature/downloads/metadata/bouall-2020-accounting-verification.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
