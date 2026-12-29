---
title: "The anatomy of out-of-sample forecasting accuracy"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "borup-2022-anatomy-out-sample"
---
# The anatomy of out-of-sample forecasting accuracy

This record registers and evaluates *The anatomy of out-of-sample forecasting accuracy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Borup, D., Goulet Coulombe, P., Rapach, D. E., Montes Schütte, E. C., & Schwenk-Nebbe, S. (2022). *The anatomy of out-of-sample forecasting accuracy*. Federal Reserve Bank of Atlanta Working Papers. Retrieved December 7, 2026, from [primary source](https://doi.org/10.29338/wp2022-16).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "borup-2022-anatomy-out-sample",
  "type": "report",
  "title": "The anatomy of out-of-sample forecasting accuracy",
  "author": [
    {
      "given": "Daniel",
      "family": "Borup"
    },
    {
      "given": "Philippe",
      "family": "Goulet Coulombe"
    },
    {
      "given": "David E.",
      "family": "Rapach"
    },
    {
      "given": "Erik Christian",
      "family": "Montes Schütte"
    },
    {
      "given": "Sander",
      "family": "Schwenk-Nebbe"
    }
  ],
  "container-title": "Federal Reserve Bank of Atlanta Working Papers",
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
  "URL": "https://doi.org/10.29338/wp2022-16",
  "DOI": "10.29338/wp2022-16"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.29338/wp2022-16`, OpenAlex `W4308464594`). Inspected abstract and bibliographic scope (1065 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1064029` bytes, SHA-256 `da80fe8dd07e6d8b721d38f0fff1d043a7465b328bc20d97ecd1df7609382cc6`) and full registry metadata snapshot (SHA-256 `e7a6574d31c3f9e9436005f24f1184e1652cbbca68034c7f39cdee96b5fb6f9f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
