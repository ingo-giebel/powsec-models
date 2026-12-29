---
title: "Evaluating Density Forecasts with Applications to Financial Risk Management"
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
reference_key: "diebold-1998-evaluating-density-forecasts"
---
# Evaluating Density Forecasts with Applications to Financial Risk Management

This record registers and evaluates *Evaluating Density Forecasts with Applications to Financial Risk Management* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Diebold, F. X., Gunther, T. A., & Tay, A. S. (1998). *Evaluating Density Forecasts with Applications to Financial Risk Management*. International Economic Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2307/2527342).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "diebold-1998-evaluating-density-forecasts",
  "type": "article-journal",
  "title": "Evaluating Density Forecasts with Applications to Financial Risk Management",
  "author": [
    {
      "given": "Francis X.",
      "family": "Diebold"
    },
    {
      "given": "Todd A.",
      "family": "Gunther"
    },
    {
      "given": "Anthony S.",
      "family": "Tay"
    }
  ],
  "container-title": "International Economic Review",
  "issued": {
    "date-parts": [
      [
        1998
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
  "URL": "https://doi.org/10.2307/2527342",
  "DOI": "10.2307/2527342"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2307/2527342`, OpenAlex `W2165410407`). Inspected abstract and bibliographic scope (446 characters of registry abstract text; `1734` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `517244` bytes, SHA-256 `331eab590c36981a7ea42d10a43ac56707ac1522a3fb37dc0fa959ac5414aab4`) and full registry metadata snapshot (SHA-256 `0ea333d0666b3febca1b8abd71344465d3c6d53438b3157612276d595598fe97`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
