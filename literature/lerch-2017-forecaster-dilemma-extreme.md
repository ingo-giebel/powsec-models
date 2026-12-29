---
title: "Forecaster’s Dilemma: Extreme Events and Forecast Evaluation"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lerch-2017-forecaster-dilemma-extreme"
---
# Forecaster’s Dilemma: Extreme Events and Forecast Evaluation

This record registers and evaluates *Forecaster’s Dilemma: Extreme Events and Forecast Evaluation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lerch, S., Thorarinsdottir, T. L., Ravazzolo, F., & Gneiting, T. (2017). *Forecaster’s Dilemma: Extreme Events and Forecast Evaluation*. Statistical Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/16-sts588).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lerch-2017-forecaster-dilemma-extreme",
  "type": "article-journal",
  "title": "Forecaster\u2019s Dilemma: Extreme Events and Forecast Evaluation",
  "author": [
    {
      "given": "Sebastian",
      "family": "Lerch"
    },
    {
      "given": "Thordis Linda",
      "family": "Thorarinsdottir"
    },
    {
      "given": "Francesco",
      "family": "Ravazzolo"
    },
    {
      "given": "Tilmann",
      "family": "Gneiting"
    }
  ],
  "container-title": "Statistical Science",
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
  "URL": "https://doi.org/10.1214/16-sts588",
  "DOI": "10.1214/16-sts588"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/16-sts588`, arXiv `1512.09244`, OpenAlex `W2216786191`). Inspected abstract and bibliographic scope (1025 characters of registry abstract text; `256` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `666571` bytes, SHA-256 `e15dde0b65fbd76d125d2193b33978b8b4a4dd6c9b7dde03920a930e3b488d77`) and full registry metadata snapshot (SHA-256 `f9ee4818d03f6d26fe824a85478eb89e3ccb5cb27592cabd2266aabcf047050c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
