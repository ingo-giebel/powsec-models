---
title: "Forecast verification for extreme value distributions with an application to probabilistic peak wind prediction"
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
reference_key: "friederichs-2012-forecast-verification"
---
# Forecast verification for extreme value distributions with an application to probabilistic peak wind prediction

This record registers and evaluates *Forecast verification for extreme value distributions with an application to probabilistic peak wind prediction* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Friederichs, P., & Thorarinsdottir, T. L. (2012). *Forecast verification for extreme value distributions with an application to probabilistic peak wind prediction*. Environmetrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/env.2176).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "friederichs-2012-forecast-verification",
  "type": "article-journal",
  "title": "Forecast verification for extreme value distributions with an application to probabilistic peak wind prediction",
  "author": [
    {
      "given": "Petra",
      "family": "Friederichs"
    },
    {
      "given": "Thordis Linda",
      "family": "Thorarinsdottir"
    }
  ],
  "container-title": "Environmetrics",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://doi.org/10.1002/env.2176",
  "DOI": "10.1002/env.2176"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/env.2176`, arXiv `1204.1022`, OpenAlex `W1573999982`). Inspected abstract and bibliographic scope (1187 characters of registry abstract text; `147` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3530988` bytes, SHA-256 `debbe6620f6e98ee95990bd69194cbcf1fd200a8860e82b58228c30e9e951377`) and full registry metadata snapshot (SHA-256 `7df22971b34876c963715bbb07c31f1619c08ffdc336f3bef2302f9a7bdf9a50`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
