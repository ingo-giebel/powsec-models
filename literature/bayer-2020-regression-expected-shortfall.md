---
title: "Regression-Based Expected Shortfall Backtesting"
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
reference_key: "bayer-2020-regression-expected-shortfall"
---
# Regression-Based Expected Shortfall Backtesting

This record registers and evaluates *Regression-Based Expected Shortfall Backtesting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bayer, S., & Dimitriadis, T. (2020). *Regression-Based Expected Shortfall Backtesting*. Journal of Financial Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbaa013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bayer-2020-regression-expected-shortfall",
  "type": "article-journal",
  "title": "Regression-Based Expected Shortfall Backtesting",
  "author": [
    {
      "given": "Sebastian",
      "family": "Bayer"
    },
    {
      "given": "Timo",
      "family": "Dimitriadis"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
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
  "URL": "https://doi.org/10.1093/jjfinec/nbaa013",
  "DOI": "10.1093/jjfinec/nbaa013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbaa013`, arXiv `1801.04112`, OpenAlex `W2784075022`). Inspected abstract and bibliographic scope (1027 characters of registry abstract text; `172` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `84338651c9aef852e2d508d6dceaf960ef1ded94f6560a5cb61670024c3e7dd8`) are staged outside version control under gitignored `literature/downloads/metadata/bayer-2020-regression-expected-shortfall.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
