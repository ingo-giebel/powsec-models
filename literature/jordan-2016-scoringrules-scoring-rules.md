---
title: "scoringRules: Scoring Rules for Parametric and Simulated Distribution Forecasts"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "jordan-2016-scoringrules-scoring-rules"
---
# scoringRules: Scoring Rules for Parametric and Simulated Distribution Forecasts

This record registers and evaluates *scoringRules: Scoring Rules for Parametric and Simulated Distribution Forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jordan, A. I., Krueger, F., Lerch, S., & Allen, S. (2016). *scoringRules: Scoring Rules for Parametric and Simulated Distribution Forecasts*. CRAN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.32614/cran.package.scoringrules).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jordan-2016-scoringrules-scoring-rules",
  "type": "software",
  "title": "scoringRules: Scoring Rules for Parametric and Simulated Distribution Forecasts",
  "author": [
    {
      "given": "Alexander I.",
      "family": "Jordan"
    },
    {
      "given": "Fabian",
      "family": "Krueger"
    },
    {
      "given": "Sebastian",
      "family": "Lerch"
    },
    {
      "given": "Sam",
      "family": "Allen"
    }
  ],
  "publisher": "CRAN",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.32614/cran.package.scoringrules",
  "DOI": "10.32614/cran.package.scoringrules"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.32614/cran.package.scoringrules`, OpenAlex `W4399583779`). Inspected CRAN package reference manual and bibliographic scope (264 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `281637` bytes, SHA-256 `a05f89b65aa216d3400147eacc3c6285bc1b5ff6c8529c155043c760ae56cd16`, CRAN R package `scoringRules` reference manual, 63 pages) and full registry metadata snapshot (SHA-256 `a42d90843ca38bfa10e8915edb316c0e24e33077902a4ce431b6dcdc59418177`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
