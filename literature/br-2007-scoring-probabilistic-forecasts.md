---
title: "Scoring Probabilistic Forecasts: The Importance of Being Proper"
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
reference_key: "br-2007-scoring-probabilistic-forecasts"
---
# Scoring Probabilistic Forecasts: The Importance of Being Proper

This record registers and evaluates *Scoring Probabilistic Forecasts: The Importance of Being Proper* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bröcker, J., & Smith, L. A. (2007). *Scoring Probabilistic Forecasts: The Importance of Being Proper*. Weather and Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/waf966.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "br-2007-scoring-probabilistic-forecasts",
  "type": "article-journal",
  "title": "Scoring Probabilistic Forecasts: The Importance of Being Proper",
  "author": [
    {
      "given": "Jochen",
      "family": "Br\u00f6cker"
    },
    {
      "given": "Leonard A.",
      "family": "Smith"
    }
  ],
  "container-title": "Weather and Forecasting",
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
  "URL": "https://doi.org/10.1175/waf966.1",
  "DOI": "10.1175/waf966.1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/waf966.1`, OpenAlex `W2153811526`). Inspected abstract and bibliographic scope (982 characters of registry abstract text; `233` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e815db7f2a97dc60b5669fbe08bb3f1abbf743297a0a4595671382bb002974f8`) are staged outside version control under gitignored `literature/downloads/metadata/br-2007-scoring-probabilistic-forecasts.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
