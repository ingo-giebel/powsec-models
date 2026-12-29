---
title: "Evaluation and Combination of Conditional Quantile Forecasts"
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
reference_key: "giacomini-2005-evaluation-combination"
---
# Evaluation and Combination of Conditional Quantile Forecasts

This record registers and evaluates *Evaluation and Combination of Conditional Quantile Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giacomini, R., & Komunjer, I. (2005). *Evaluation and Combination of Conditional Quantile Forecasts*. Journal of Business and Economic Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1198/073500105000000018).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giacomini-2005-evaluation-combination",
  "type": "article-journal",
  "title": "Evaluation and Combination of Conditional Quantile Forecasts",
  "author": [
    {
      "given": "Raffaella",
      "family": "Giacomini"
    },
    {
      "given": "Ivana",
      "family": "Komunjer"
    }
  ],
  "container-title": "Journal of Business and Economic Statistics",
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
  "URL": "https://doi.org/10.1198/073500105000000018",
  "DOI": "10.1198/073500105000000018"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1198/073500105000000018`, OpenAlex `W3125342451`). Inspected abstract and bibliographic scope (694 characters of registry abstract text; `330` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `581895` bytes, SHA-256 `cb165103f0d1f1958907d530d4d25448f5c723d74fa75f0f1647bde54b07fdf2`) and full registry metadata snapshot (SHA-256 `3fcbda3c77562736874f937ad4a995f2cc8c00b81d60809dbc7faf87df7f60cc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
