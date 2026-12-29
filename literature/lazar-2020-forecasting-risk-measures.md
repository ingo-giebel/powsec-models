---
title: "Forecasting risk measures using intraday data in a generalized autoregressive score framework"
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
reference_key: "lazar-2020-forecasting-risk-measures"
---
# Forecasting risk measures using intraday data in a generalized autoregressive score framework

This record registers and evaluates *Forecasting risk measures using intraday data in a generalized autoregressive score framework* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lazar, E., & Xue, X. (2020). *Forecasting risk measures using intraday data in a generalized autoregressive score framework*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2019.10.007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lazar-2020-forecasting-risk-measures",
  "type": "article-journal",
  "title": "Forecasting risk measures using intraday data in a generalized autoregressive score framework",
  "author": [
    {
      "given": "Emese",
      "family": "Lazar"
    },
    {
      "given": "Xiaohan",
      "family": "Xue"
    }
  ],
  "container-title": "International Journal of Forecasting",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2019.10.007",
  "DOI": "10.1016/j.ijforecast.2019.10.007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2019.10.007`, OpenAlex `W2952447090`). Inspected abstract and bibliographic scope (1187 characters of registry abstract text; `46` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `95c51d332642e9253c3aa8e5bfcb1675b17bf07ef83df6402f50035d2308a44f`) are staged outside version control under gitignored `literature/downloads/metadata/lazar-2020-forecasting-risk-measures.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
