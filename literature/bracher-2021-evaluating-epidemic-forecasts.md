---
title: "Evaluating epidemic forecasts in an interval format"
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
reference_key: "bracher-2021-evaluating-epidemic-forecasts"
---
# Evaluating epidemic forecasts in an interval format

This record registers and evaluates *Evaluating epidemic forecasts in an interval format* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bracher, J., Ray, E. L., Gneiting, T., & Reich, N. G. (2021). *Evaluating epidemic forecasts in an interval format*. PLoS Computational Biology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pcbi.1008618).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bracher-2021-evaluating-epidemic-forecasts",
  "type": "article-journal",
  "title": "Evaluating epidemic forecasts in an interval format",
  "author": [
    {
      "given": "Johannes",
      "family": "Bracher"
    },
    {
      "given": "Evan L",
      "family": "Ray"
    },
    {
      "given": "Tilmann",
      "family": "Gneiting"
    },
    {
      "given": "Nicholas G",
      "family": "Reich"
    }
  ],
  "container-title": "PLoS Computational Biology",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1371/journal.pcbi.1008618",
  "DOI": "10.1371/journal.pcbi.1008618"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pcbi.1008618`, arXiv `2005.12881`, OpenAlex `W3031381838`). Inspected abstract and bibliographic scope (1084 characters of registry abstract text; `440` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b77897c61db80da7266754951f5cfe3dfd8452c27ed3daeef12978d8a6e0e41e`) are staged outside version control under gitignored `literature/downloads/metadata/bracher-2021-evaluating-epidemic-forecasts.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
