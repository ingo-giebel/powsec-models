---
title: "Robust estimation of the range-based GARCH model: Forecasting volatility, value at risk and expected shortfall of cryptocurrencies"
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
reference_key: "fiszeder-2024-robust-estimation-range"
---
# Robust estimation of the range-based GARCH model: Forecasting volatility, value at risk and expected shortfall of cryptocurrencies

This record registers and evaluates *Robust estimation of the range-based GARCH model: Forecasting volatility, value at risk and expected shortfall of cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fiszeder, P., Małecka, M., & Molnár, P. (2024). *Robust estimation of the range-based GARCH model: Forecasting volatility, value at risk and expected shortfall of cryptocurrencies*. Economic Modeling. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.econmod.2024.106887).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fiszeder-2024-robust-estimation-range",
  "type": "article-journal",
  "title": "Robust estimation of the range-based GARCH model: Forecasting volatility, value at risk and expected shortfall of cryptocurrencies",
  "author": [
    {
      "given": "Piotr",
      "family": "Fiszeder"
    },
    {
      "given": "Marta",
      "family": "Ma\u0142ecka"
    },
    {
      "given": "P\u00e9ter",
      "family": "Moln\u00e1r"
    }
  ],
  "container-title": "Economic Modeling",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1016/j.econmod.2024.106887",
  "DOI": "10.1016/j.econmod.2024.106887"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.econmod.2024.106887`, OpenAlex `W4402547162`). Inspected abstract and bibliographic scope (1001 characters of registry abstract text; `32` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0e507f03ce6552e712db062896526747cb547efbb6b9bebb66e7df6ebcdec886`) are staged outside version control under gitignored `literature/downloads/metadata/fiszeder-2024-robust-estimation-range.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
