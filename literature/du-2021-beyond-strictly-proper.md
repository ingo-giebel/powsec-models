---
title: "Beyond Strictly Proper Scoring Rules: The Importance of Being Local"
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
reference_key: "du-2021-beyond-strictly-proper"
---
# Beyond Strictly Proper Scoring Rules: The Importance of Being Local

This record registers and evaluates *Beyond Strictly Proper Scoring Rules: The Importance of Being Local* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Du, H. (2021). *Beyond Strictly Proper Scoring Rules: The Importance of Being Local*. Weather and Forecasting. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1175/waf-d-19-0205.1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "du-2021-beyond-strictly-proper",
  "type": "article-journal",
  "title": "Beyond Strictly Proper Scoring Rules: The Importance of Being Local",
  "author": [
    {
      "given": "Hailiang",
      "family": "Du"
    }
  ],
  "container-title": "Weather and Forecasting",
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
  "URL": "https://doi.org/10.1175/waf-d-19-0205.1",
  "DOI": "10.1175/waf-d-19-0205.1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1175/waf-d-19-0205.1`, arXiv `2012.12499`, OpenAlex `W3118633798`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `24` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8aaae9128da25a9ad13e82e04bcff30f6b5f5293c024681ad23c22eda8d072af`) are staged outside version control under gitignored `literature/downloads/metadata/du-2021-beyond-strictly-proper.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
