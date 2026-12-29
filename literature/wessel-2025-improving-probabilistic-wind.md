---
title: "Improving Probabilistic Forecasts of Extreme Wind Speeds by Training Statistical Postprocessing Models with Weighted Scoring Rules"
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
reference_key: "wessel-2025-improving-probabilistic-wind"
---
# Improving Probabilistic Forecasts of Extreme Wind Speeds by Training Statistical Postprocessing Models with Weighted Scoring Rules

This record registers and evaluates *Improving Probabilistic Forecasts of Extreme Wind Speeds by Training Statistical Postprocessing Models with Weighted Scoring Rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wessel, J. B., Ferro, C. A. T., Evans, G. R., & Kwasniok, F. (2025). *Improving Probabilistic Forecasts of Extreme Wind Speeds by Training Statistical Postprocessing Models with Weighted Scoring Rules*. Monthly Weather Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/mwr-d-24-0151.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wessel-2025-improving-probabilistic-wind",
  "type": "article-journal",
  "title": "Improving Probabilistic Forecasts of Extreme Wind Speeds by Training Statistical Postprocessing Models with Weighted Scoring Rules",
  "author": [
    {
      "given": "Jakob Benjamin",
      "family": "Wessel"
    },
    {
      "given": "Christopher A. T.",
      "family": "Ferro"
    },
    {
      "given": "Gavin R.",
      "family": "Evans"
    },
    {
      "given": "Frank",
      "family": "Kwasniok"
    }
  ],
  "container-title": "Monthly Weather Review",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1175/mwr-d-24-0151.1",
  "DOI": "10.1175/mwr-d-24-0151.1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/mwr-d-24-0151.1`, arXiv `2407.15900`, OpenAlex `W4409813003`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `af755a79a6c25ea251293216f6b1c32cc0e64860ae6cbe0f0a31b9379ae5cf22`) are staged outside version control under gitignored `literature/downloads/metadata/wessel-2025-improving-probabilistic-wind.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
