---
title: "Forecasting regional GDPs: a comparison with spatial dynamic panel data models"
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
reference_key: "bill-2023-forecasting-regional-gdps"
---
# Forecasting regional GDPs: a comparison with spatial dynamic panel data models

This record registers and evaluates *Forecasting regional GDPs: a comparison with spatial dynamic panel data models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Billé, A. G., Tomelleri, A., & Ravazzolo, F. (2023). *Forecasting regional GDPs: a comparison with spatial dynamic panel data models*. Spatial Economic Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/17421772.2023.2199034).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bill-2023-forecasting-regional-gdps",
  "type": "article-journal",
  "title": "Forecasting regional GDPs: a comparison with spatial dynamic panel data models",
  "author": [
    {
      "given": "Anna Gloria",
      "family": "Bill\u00e9"
    },
    {
      "given": "Alessio",
      "family": "Tomelleri"
    },
    {
      "given": "Francesco",
      "family": "Ravazzolo"
    }
  ],
  "container-title": "Spatial Economic Analysis",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1080/17421772.2023.2199034",
  "DOI": "10.1080/17421772.2023.2199034"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/17421772.2023.2199034`, OpenAlex `W4226425462`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `24` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ea43be5c10909e20769345af45f5ab9e1efe4859efb16989500789bea39bcf8a`) are staged outside version control under gitignored `literature/downloads/metadata/bill-2023-forecasting-regional-gdps.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
