---
title: "Locally tail-scale invariant scoring rules for evaluation of extreme value forecasts"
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
reference_key: "lafsd-2024-locally-tail-scale"
---
# Locally tail-scale invariant scoring rules for evaluation of extreme value forecasts

This record registers and evaluates *Locally tail-scale invariant scoring rules for evaluation of extreme value forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ólafsdóttir, H. K., Rootzén, H., & Bolin, D. (2024). *Locally tail-scale invariant scoring rules for evaluation of extreme value forecasts*. International Journal of Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ijforecast.2024.02.007).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lafsd-2024-locally-tail-scale",
  "type": "article-journal",
  "title": "Locally tail-scale invariant scoring rules for evaluation of extreme value forecasts",
  "author": [
    {
      "given": "Helga Krist\u00edn",
      "family": "\u00d3lafsd\u00f3ttir"
    },
    {
      "given": "Holger",
      "family": "Rootz\u00e9n"
    },
    {
      "given": "David",
      "family": "Bolin"
    }
  ],
  "container-title": "International Journal of Forecasting",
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
  "URL": "https://doi.org/10.1016/j.ijforecast.2024.02.007",
  "DOI": "10.1016/j.ijforecast.2024.02.007"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ijforecast.2024.02.007`, arXiv `2306.15088`, OpenAlex `W4393946788`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `9` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3f1f7ebd1141c404a8d334e5aa7bb9ce134b79435800f11df314a8a418ef8324`) are staged outside version control under gitignored `literature/downloads/metadata/lafsd-2024-locally-tail-scale.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
