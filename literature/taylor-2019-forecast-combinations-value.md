---
title: "Forecast combinations for value at risk and expected shortfall"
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
reference_key: "taylor-2019-forecast-combinations-value"
---
# Forecast combinations for value at risk and expected shortfall

This record registers and evaluates *Forecast combinations for value at risk and expected shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Taylor, J. W. (2019). *Forecast combinations for value at risk and expected shortfall*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2019.05.014).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "taylor-2019-forecast-combinations-value",
  "type": "article-journal",
  "title": "Forecast combinations for value at risk and expected shortfall",
  "author": [
    {
      "given": "James W.",
      "family": "Taylor"
    }
  ],
  "container-title": "International Journal of Forecasting",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2019.05.014",
  "DOI": "10.1016/j.ijforecast.2019.05.014"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2019.05.014`, OpenAlex `W2977405358`). Inspected registry bibliographic record, venue classification, and citation metadata (`120` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1bcb223fe8660f3a5bea171b19a761b912c629a51c1fc3d99f1980e86afca72d`) are staged outside version control under gitignored `literature/downloads/metadata/taylor-2019-forecast-combinations-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `19/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
