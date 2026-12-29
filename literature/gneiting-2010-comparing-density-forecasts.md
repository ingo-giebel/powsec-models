---
title: "Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules"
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
reference_key: "gneiting-2010-comparing-density-forecasts"
---
# Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules

This record registers and evaluates *Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gneiting, T., & Ranjan, R. (2010). *Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules*. Journal of Business and Economic Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1198/jbes.2010.08110).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gneiting-2010-comparing-density-forecasts",
  "type": "article-journal",
  "title": "Comparing Density Forecasts Using Threshold- and Quantile-Weighted Scoring Rules",
  "author": [
    {
      "given": "Tilmann",
      "family": "Gneiting"
    },
    {
      "given": "Roopesh",
      "family": "Ranjan"
    }
  ],
  "container-title": "Journal of Business and Economic Statistics",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1198/jbes.2010.08110",
  "DOI": "10.1198/jbes.2010.08110"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1198/jbes.2010.08110`, OpenAlex `W2065089656`). Inspected abstract and bibliographic scope (785 characters of registry abstract text; `706` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `60d7738c9459ec41c69067b49108b5dd5150ac813d59eaa76b66269b0d7271d5`) are staged outside version control under gitignored `literature/downloads/metadata/gneiting-2010-comparing-density-forecasts.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Gneiting & Ranjan (2011) predeclared threshold- and quantile-weighted strictly proper scoring rules avoiding post-hoc outcome selection bias in tail forecast evaluation. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
