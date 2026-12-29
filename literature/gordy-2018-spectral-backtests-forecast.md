---
title: "Spectral Backtests of Forecast Distributions with Application to Risk Management"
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
reference_key: "gordy-2018-spectral-backtests-forecast"
---
# Spectral Backtests of Forecast Distributions with Application to Risk Management

This record registers and evaluates *Spectral Backtests of Forecast Distributions with Application to Risk Management* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gordy, M. B., & McNeil, A. J. (2018). *Spectral Backtests of Forecast Distributions with Application to Risk Management*. Finance and Economics Discussion Series. Retrieved December 7, 2026, from [primary source](https://doi.org/10.17016/feds.2018.021).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gordy-2018-spectral-backtests-forecast",
  "type": "article-journal",
  "title": "Spectral Backtests of Forecast Distributions with Application to Risk Management",
  "author": [
    {
      "given": "Michael B.",
      "family": "Gordy"
    },
    {
      "given": "Alexander J.",
      "family": "McNeil"
    }
  ],
  "container-title": "Finance and Economics Discussion Series",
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
  "URL": "https://doi.org/10.17016/feds.2018.021",
  "DOI": "10.17016/feds.2018.021"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.17016/feds.2018.021`, OpenAlex `W2744991324`). Inspected abstract and bibliographic scope (710 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `774518` bytes, SHA-256 `f9bd80113e434a6231f183913fa645298aeef3267bb320edfe33a80829b450e8`) and full registry metadata snapshot (SHA-256 `71281349d23700bddb31d40984b4aee6c37b699696398d7cee40e1d97a49f9c3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
