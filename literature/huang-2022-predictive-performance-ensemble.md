---
title: "Predictive performance of ensemble hydroclimatic forecasts: Verification metrics, diagnostic plots and forecast attributes"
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
reference_key: "huang-2022-predictive-performance-ensemble"
---
# Predictive performance of ensemble hydroclimatic forecasts: Verification metrics, diagnostic plots and forecast attributes

This record registers and evaluates *Predictive performance of ensemble hydroclimatic forecasts: Verification metrics, diagnostic plots and forecast attributes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, Z., & Zhao, T. (2022). *Predictive performance of ensemble hydroclimatic forecasts: Verification metrics, diagnostic plots and forecast attributes*. Wiley Interdisciplinary Reviews Water. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/wat2.1580).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2022-predictive-performance-ensemble",
  "type": "article-journal",
  "title": "Predictive performance of ensemble hydroclimatic forecasts: Verification metrics, diagnostic plots and forecast attributes",
  "author": [
    {
      "given": "Zeqing",
      "family": "Huang"
    },
    {
      "given": "Tongtiegang",
      "family": "Zhao"
    }
  ],
  "container-title": "Wiley Interdisciplinary Reviews Water",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1002/wat2.1580",
  "DOI": "10.1002/wat2.1580"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/wat2.1580`, OpenAlex `W4210508358`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `71` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dae3a085fbe303815f4353edfc48fe9f16dc44bd17ccbf5842e0b0a4d7a3cd5f`) are staged outside version control under gitignored `literature/downloads/metadata/huang-2022-predictive-performance-ensemble.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
