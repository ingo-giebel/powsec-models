---
title: "Estimation and Inference for the Joint Autoregressive Quantile-Expected Shortfall Model"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "cai-2026-estimation-inference-joint"
---
# Estimation and Inference for the Joint Autoregressive Quantile-Expected Shortfall Model

This record registers and evaluates *Estimation and Inference for the Joint Autoregressive Quantile-Expected Shortfall Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cai, P., Tan, K. M., & He, X. (2026). *Estimation and Inference for the Joint Autoregressive Quantile-Expected Shortfall Model*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2610.25730).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cai-2026-estimation-inference-joint",
  "type": "report",
  "title": "Estimation and Inference for the Joint Autoregressive Quantile-Expected Shortfall Model",
  "author": [
    {
      "given": "Peiyao",
      "family": "Cai"
    },
    {
      "given": "Kean Ming",
      "family": "Tan"
    },
    {
      "given": "Xuming",
      "family": "He"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.48550/arxiv.2610.25730",
  "DOI": "10.48550/arxiv.2610.25730"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2610.25730`, arXiv `2610.25730`, OpenAlex `W7223062747`). Inspected abstract and bibliographic scope (907 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `482606` bytes, SHA-256 `b61a36aa92a687ed5b15b72814202b00a85cf8893e8725e29a831d4abbca9f16`) and full registry metadata snapshot (SHA-256 `b7b096af8ce048487bf9b73b22ca2750566b4f7072e446a090d306e097ef44fc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
