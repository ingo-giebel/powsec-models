---
title: "Accuracy, unbiasedness and efficiency of professional macroeconomic forecasts: An empirical comparison for the G7"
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
reference_key: "dovern-2010-accuracy-unbiasedness"
---
# Accuracy, unbiasedness and efficiency of professional macroeconomic forecasts: An empirical comparison for the G7

This record registers and evaluates *Accuracy, unbiasedness and efficiency of professional macroeconomic forecasts: An empirical comparison for the G7* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dovern, J., & Weisser, J. (2010). *Accuracy, unbiasedness and efficiency of professional macroeconomic forecasts: An empirical comparison for the G7*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2010.05.016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dovern-2010-accuracy-unbiasedness",
  "type": "article-journal",
  "title": "Accuracy, unbiasedness and efficiency of professional macroeconomic forecasts: An empirical comparison for the G7",
  "author": [
    {
      "given": "Jonas",
      "family": "Dovern"
    },
    {
      "given": "Johannes",
      "family": "Weisser"
    }
  ],
  "container-title": "International Journal of Forecasting",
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2010.05.016",
  "DOI": "10.1016/j.ijforecast.2010.05.016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2010.05.016`, OpenAlex `W1488772930`). Inspected registry bibliographic record, venue classification, and citation metadata (`164` recorded citations at verification). A verified local artifact (`application/pdf`, `598028` bytes, SHA-256 `2e3b6c3a40269e18439e277ee6d126418e9317ea2fa6a6d23cb13d81b61632ea`) and full registry metadata snapshot (SHA-256 `8b10845263711d689bb4653f6ab9e536c21812f729a40a7ee7af052a943787f4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
