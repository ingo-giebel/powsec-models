---
title: "Accuracy and bias of experts’ adjusted forecasts"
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
reference_key: "lin-2014-accuracy-bias-experts"
---
# Accuracy and bias of experts’ adjusted forecasts

This record registers and evaluates *Accuracy and bias of experts’ adjusted forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lin, V. S., Goodwin, P. B., & Song, H. (2014). *Accuracy and bias of experts’ adjusted forecasts*. Annals of Tourism Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.annals.2014.06.005).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lin-2014-accuracy-bias-experts",
  "type": "article-journal",
  "title": "Accuracy and bias of experts\u2019 adjusted forecasts",
  "author": [
    {
      "given": "Vera Shanshan",
      "family": "Lin"
    },
    {
      "given": "Paul B.",
      "family": "Goodwin"
    },
    {
      "given": "Haiyan",
      "family": "Song"
    }
  ],
  "container-title": "Annals of Tourism Research",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1016/j.annals.2014.06.005",
  "DOI": "10.1016/j.annals.2014.06.005"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.annals.2014.06.005`, OpenAlex `W1982325090`). Inspected registry bibliographic record, venue classification, and citation metadata (`49` recorded citations at verification). A verified local artifact (`application/pdf`, `652188` bytes, SHA-256 `4252db3e353045e9b467b5e9263772ee5bc28dc67f3774d2694d80b7e3fae3ca`) and full registry metadata snapshot (SHA-256 `13e215502a794175701c03faaa3ecf80622af32e70312520e64424a0ec12b34e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
