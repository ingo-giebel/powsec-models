---
title: "Variogram-Based Proper Scoring Rules for Probabilistic Forecasts of Multivariate Quantities"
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
reference_key: "scheuerer-2015-variogram-proper-scoring"
---
# Variogram-Based Proper Scoring Rules for Probabilistic Forecasts of Multivariate Quantities

This record registers and evaluates *Variogram-Based Proper Scoring Rules for Probabilistic Forecasts of Multivariate Quantities* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Scheuerer, M., & Hamill, T. M. (2015). *Variogram-Based Proper Scoring Rules for Probabilistic Forecasts of Multivariate Quantities*. Monthly Weather Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/mwr-d-14-00269.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "scheuerer-2015-variogram-proper-scoring",
  "type": "article-journal",
  "title": "Variogram-Based Proper Scoring Rules for Probabilistic Forecasts of Multivariate Quantities",
  "author": [
    {
      "given": "Michael",
      "family": "Scheuerer"
    },
    {
      "given": "Thomas M.",
      "family": "Hamill"
    }
  ],
  "container-title": "Monthly Weather Review",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1175/mwr-d-14-00269.1",
  "DOI": "10.1175/mwr-d-14-00269.1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/mwr-d-14-00269.1`, OpenAlex `W1976805477`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `284` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `42662cc8d8c79c4088eb6bfdb03a2c411aef3d316a6d120d48b84ad94853eea0`) are staged outside version control under gitignored `literature/downloads/metadata/scheuerer-2015-variogram-proper-scoring.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
