---
title: "Strictly Proper Scoring Rules, Prediction, and Estimation"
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
reference_key: "gneiting-2007-strictly-proper-scoring"
---
# Strictly Proper Scoring Rules, Prediction, and Estimation

This record registers and evaluates *Strictly Proper Scoring Rules, Prediction, and Estimation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gneiting, T., & Raftery, A. E. (2007). *Strictly Proper Scoring Rules, Prediction, and Estimation*. Journal of the American Statistical Association. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1198/016214506000001437).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gneiting-2007-strictly-proper-scoring",
  "type": "article-journal",
  "title": "Strictly Proper Scoring Rules, Prediction, and Estimation",
  "author": [
    {
      "given": "Tilmann",
      "family": "Gneiting"
    },
    {
      "given": "Adrian E.",
      "family": "Raftery"
    }
  ],
  "container-title": "Journal of the American Statistical Association",
  "issued": {
    "date-parts": [
      [
        2007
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
  "URL": "https://doi.org/10.1198/016214506000001437",
  "DOI": "10.1198/016214506000001437"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1198/016214506000001437`, OpenAlex `W2025720061`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `9475` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f431c0aa6571eeb23d6c37dbc83841a3a519252af21bbb80d21594ef0e00637e`) are staged outside version control under gitignored `literature/downloads/metadata/gneiting-2007-strictly-proper-scoring.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Gneiting & Raftery (2007) JASA theory of strictly proper scoring rules, CRPS, and calibration. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
