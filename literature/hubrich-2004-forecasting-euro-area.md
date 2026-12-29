---
title: "Forecasting euro area inflation: Does aggregating forecasts by HICP component improve forecast accuracy?"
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
reference_key: "hubrich-2004-forecasting-euro-area"
---
# Forecasting euro area inflation: Does aggregating forecasts by HICP component improve forecast accuracy?

This record registers and evaluates *Forecasting euro area inflation: Does aggregating forecasts by HICP component improve forecast accuracy?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hubrich, K. (2004). *Forecasting euro area inflation: Does aggregating forecasts by HICP component improve forecast accuracy?*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2004.04.005).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hubrich-2004-forecasting-euro-area",
  "type": "article-journal",
  "title": "Forecasting euro area inflation: Does aggregating forecasts by HICP component improve forecast accuracy?",
  "author": [
    {
      "given": "Kirstin",
      "family": "Hubrich"
    }
  ],
  "container-title": "International Journal of Forecasting",
  "issued": {
    "date-parts": [
      [
        2004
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2004.04.005",
  "DOI": "10.1016/j.ijforecast.2004.04.005"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2004.04.005`, OpenAlex `W1594179482`). Inspected registry bibliographic record, venue classification, and citation metadata (`224` recorded citations at verification). A verified local artifact (`application/pdf`, `261713` bytes, SHA-256 `a16f310db28d51eb99d38cd58ff214d51ffd69303ae246bb36b792cac25e1cf0`) and full registry metadata snapshot (SHA-256 `0ac93ac99e23f6b2c2e564b6e75e1bd67e53b0b46fd3e38ddf3f18ffef283c84`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
