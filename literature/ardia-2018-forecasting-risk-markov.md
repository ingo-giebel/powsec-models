---
title: "Forecasting risk with Markov-switching GARCH models:A large-scale performance study"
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
reference_key: "ardia-2018-forecasting-risk-markov"
---
# Forecasting risk with Markov-switching GARCH models:A large-scale performance study

This record registers and evaluates *Forecasting risk with Markov-switching GARCH models:A large-scale performance study* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ardia, D., Bluteau, K., Boudt, K., & Catania, L. (2018). *Forecasting risk with Markov-switching GARCH models:A large-scale performance study*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2018.05.004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ardia-2018-forecasting-risk-markov",
  "type": "article-journal",
  "title": "Forecasting risk with Markov-switching GARCH models:A large-scale performance study",
  "author": [
    {
      "given": "David",
      "family": "Ardia"
    },
    {
      "given": "Keven",
      "family": "Bluteau"
    },
    {
      "given": "Kris",
      "family": "Boudt"
    },
    {
      "given": "Leopoldo",
      "family": "Catania"
    }
  ],
  "container-title": "International Journal of Forecasting",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2018.05.004",
  "DOI": "10.1016/j.ijforecast.2018.05.004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2018.05.004`, OpenAlex `W2896067967`). Inspected abstract and bibliographic scope (566 characters of registry abstract text; `223` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d47f058d12009437be961d939f3509fc32897afc363c6675d6dca36507e28758`) are staged outside version control under gitignored `literature/downloads/metadata/ardia-2018-forecasting-risk-markov.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
