---
title: "Robust estimation and inference for expected shortfall regression with many regressors"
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
reference_key: "he-2023-robust-estimation-inference"
---
# Robust estimation and inference for expected shortfall regression with many regressors

This record registers and evaluates *Robust estimation and inference for expected shortfall regression with many regressors* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, X., Tan, K. M., & Zhou, W. (2023). *Robust estimation and inference for expected shortfall regression with many regressors*. Journal of the Royal Statistical Society Series B (Statistical Methodology). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jrsssb/qkad063).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2023-robust-estimation-inference",
  "type": "article-journal",
  "title": "Robust estimation and inference for expected shortfall regression with many regressors",
  "author": [
    {
      "given": "Xuming",
      "family": "He"
    },
    {
      "given": "Kean Ming",
      "family": "Tan"
    },
    {
      "given": "Wen\u2010Xin",
      "family": "Zhou"
    }
  ],
  "container-title": "Journal of the Royal Statistical Society Series B (Statistical Methodology)",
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
  "URL": "https://doi.org/10.1093/jrsssb/qkad063",
  "DOI": "10.1093/jrsssb/qkad063"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jrsssb/qkad063`, arXiv `2212.05565`, OpenAlex `W4380591198`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `37` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1374013` bytes, SHA-256 `5180204f4519da13fde908383e32a82f73caea8ad38e4cf892846b07648409d6`) and full registry metadata snapshot (SHA-256 `ee6a6c9e5b2bf624774f75124cb29f338c41cdf15ccc6a458a242306f4ba35a6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
