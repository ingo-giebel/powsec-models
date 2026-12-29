---
title: "Verification of solar irradiance probabilistic forecasts"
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
reference_key: "lauret-2019-verification-solar-irradiance"
---
# Verification of solar irradiance probabilistic forecasts

This record registers and evaluates *Verification of solar irradiance probabilistic forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lauret, P., David, M., & Pinson, P. (2019). *Verification of solar irradiance probabilistic forecasts*. Solar Energy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.solener.2019.10.041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lauret-2019-verification-solar-irradiance",
  "type": "article-journal",
  "title": "Verification of solar irradiance probabilistic forecasts",
  "author": [
    {
      "given": "Philippe",
      "family": "Lauret"
    },
    {
      "given": "Mathieu",
      "family": "David"
    },
    {
      "given": "Pierre",
      "family": "Pinson"
    }
  ],
  "container-title": "Solar Energy",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1016/j.solener.2019.10.041",
  "DOI": "10.1016/j.solener.2019.10.041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.solener.2019.10.041`, OpenAlex `W2987052531`). Inspected registry bibliographic record, venue classification, and citation metadata (`170` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8632b5dfb355431adf0fe6f00017e2b1047ac3db03ab91339bc8755a187bb992`) are staged outside version control under gitignored `literature/downloads/metadata/lauret-2019-verification-solar-irradiance.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `20/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
