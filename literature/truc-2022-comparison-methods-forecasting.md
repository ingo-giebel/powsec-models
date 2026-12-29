---
title: "A comparison of methods for forecasting value at risk and expected shortfall of cryptocurrencies"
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
reference_key: "truc-2022-comparison-methods-forecasting"
---
# A comparison of methods for forecasting value at risk and expected shortfall of cryptocurrencies

This record registers and evaluates *A comparison of methods for forecasting value at risk and expected shortfall of cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Trucíos, C., & Taylor, J. W. (2022). *A comparison of methods for forecasting value at risk and expected shortfall of cryptocurrencies*. Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/for.2929).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "truc-2022-comparison-methods-forecasting",
  "type": "article-journal",
  "title": "A comparison of methods for forecasting value at risk and expected shortfall of cryptocurrencies",
  "author": [
    {
      "given": "Carlos",
      "family": "Truc\u00edos"
    },
    {
      "given": "James W.",
      "family": "Taylor"
    }
  ],
  "container-title": "Journal of Forecasting",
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
  "URL": "https://doi.org/10.1002/for.2929",
  "DOI": "10.1002/for.2929"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/for.2929`, OpenAlex `W4308712869`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `59` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ffd7fa45e39d99e6556e47849395ce910df0b14ca269de2ecd65619d1ef6d92e`) are staged outside version control under gitignored `literature/downloads/metadata/truc-2022-comparison-methods-forecasting.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
