---
title: "Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics"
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
reference_key: "hansen-2015-equivalence-out-sample"
---
# Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics

This record registers and evaluates *Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hansen, P. R., & Timmermann, A. (2015). *Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics*. Econometrica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3982/ecta10581).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hansen-2015-equivalence-out-sample",
  "type": "article-journal",
  "title": "Equivalence Between Out-of-Sample Forecast Comparisons and Wald Statistics",
  "author": [
    {
      "given": "Peter Reinhard",
      "family": "Hansen"
    },
    {
      "given": "Allan",
      "family": "Timmermann"
    }
  ],
  "container-title": "Econometrica",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.3982/ecta10581",
  "DOI": "10.3982/ecta10581"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3982/ecta10581`, OpenAlex `W2120810099`). Inspected abstract and bibliographic scope (646 characters of registry abstract text; `56` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `877f9e4f33dd4c9ceb1dfe143f242d54d34f05426d497f4e2cd79d3d75761727`) are staged outside version control under gitignored `literature/downloads/metadata/hansen-2015-equivalence-out-sample.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
