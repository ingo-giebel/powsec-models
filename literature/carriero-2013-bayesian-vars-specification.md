---
title: "Bayesian VARs: Specification Choices and Forecast Accuracy"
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
reference_key: "carriero-2013-bayesian-vars-specification"
---
# Bayesian VARs: Specification Choices and Forecast Accuracy

This record registers and evaluates *Bayesian VARs: Specification Choices and Forecast Accuracy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Carriero, A., Clark, T. E., & Marcellino, M. G. (2013). *Bayesian VARs: Specification Choices and Forecast Accuracy*. Journal of Applied Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/jae.2315).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "carriero-2013-bayesian-vars-specification",
  "type": "article-journal",
  "title": "Bayesian VARs: Specification Choices and Forecast Accuracy",
  "author": [
    {
      "given": "Andrea",
      "family": "Carriero"
    },
    {
      "given": "Todd E.",
      "family": "Clark"
    },
    {
      "given": "Massimiliano Giuseppe",
      "family": "Marcellino"
    }
  ],
  "container-title": "Journal of Applied Econometrics",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1002/jae.2315",
  "DOI": "10.1002/jae.2315"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/jae.2315`, OpenAlex `W3121748989`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `297` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `833cb73745c2b75cbd457127416628d6d4dd27b53e942727203de86a47357c48`) are staged outside version control under gitignored `literature/downloads/metadata/carriero-2013-bayesian-vars-specification.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
