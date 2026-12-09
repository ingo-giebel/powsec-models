---
title: "Forecasting accuracy evaluation of tourist arrivals"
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
reference_key: "hassani-2017-forecasting-accuracy-tourist"
---
# Forecasting accuracy evaluation of tourist arrivals

This record registers and evaluates *Forecasting accuracy evaluation of tourist arrivals* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hassani, H., Silva, E. S., Antonakakis, N., Filis, G. N., & Gupta, R. (2017). *Forecasting accuracy evaluation of tourist arrivals*. Annals of Tourism Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.annals.2017.01.008).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hassani-2017-forecasting-accuracy-tourist",
  "type": "article-journal",
  "title": "Forecasting accuracy evaluation of tourist arrivals",
  "author": [
    {
      "given": "Hossein",
      "family": "Hassani"
    },
    {
      "given": "Emmanuel Sirimal",
      "family": "Silva"
    },
    {
      "given": "Nikolaos",
      "family": "Antonakakis"
    },
    {
      "given": "George N.",
      "family": "Filis"
    },
    {
      "given": "Rangan",
      "family": "Gupta"
    }
  ],
  "container-title": "Annals of Tourism Research",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1016/j.annals.2017.01.008",
  "DOI": "10.1016/j.annals.2017.01.008"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.annals.2017.01.008`, OpenAlex `W2585667993`). Inspected registry bibliographic record, venue classification, and citation metadata (`183` recorded citations at verification). A verified local artifact (`application/pdf`, `301654` bytes, SHA-256 `5f5c8bb2ea6ac66186dfcf75a7c133d498bb5b81ba758572af3ab6c9e24b7221`) and full registry metadata snapshot (SHA-256 `60bf105cbe11564ead2d100b99cd95aead3eb876d200ffbcc7a6a928010eacd5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
