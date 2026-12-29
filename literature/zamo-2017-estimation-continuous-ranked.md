---
title: "Estimation of the Continuous Ranked Probability Score with Limited Information and Applications to Ensemble Weather Forecasts"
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
reference_key: "zamo-2017-estimation-continuous-ranked"
---
# Estimation of the Continuous Ranked Probability Score with Limited Information and Applications to Ensemble Weather Forecasts

This record registers and evaluates *Estimation of the Continuous Ranked Probability Score with Limited Information and Applications to Ensemble Weather Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zamo, M., & Naveau, P. (2017). *Estimation of the Continuous Ranked Probability Score with Limited Information and Applications to Ensemble Weather Forecasts*. Mathematical Geosciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11004-017-9709-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zamo-2017-estimation-continuous-ranked",
  "type": "article-journal",
  "title": "Estimation of the Continuous Ranked Probability Score with Limited Information and Applications to Ensemble Weather Forecasts",
  "author": [
    {
      "given": "Micha\u00ebl",
      "family": "Zamo"
    },
    {
      "given": "Philippe",
      "family": "Naveau"
    }
  ],
  "container-title": "Mathematical Geosciences",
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
  "URL": "https://doi.org/10.1007/s11004-017-9709-7",
  "DOI": "10.1007/s11004-017-9709-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11004-017-9709-7`, OpenAlex `W2769752211`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `266` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1205456` bytes, SHA-256 `a7eadea9ea8225596c7a66e2315fea1d557e113e71d3277ff1ed3b1634fdd437`) and full registry metadata snapshot (SHA-256 `02771792d3aa1cb9f65b68609bb750e08e7c354bcb9f64c3635895d0bc063c3d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
