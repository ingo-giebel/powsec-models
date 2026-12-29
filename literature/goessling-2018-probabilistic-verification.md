---
title: "A probabilistic verification score for contours: Methodology and application to Arctic ice‐edge forecasts"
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
reference_key: "goessling-2018-probabilistic-verification"
---
# A probabilistic verification score for contours: Methodology and application to Arctic ice‐edge forecasts

This record registers and evaluates *A probabilistic verification score for contours: Methodology and application to Arctic ice‐edge forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Goessling, H., & Jung, T. J. (2018). *A probabilistic verification score for contours: Methodology and application to Arctic ice‐edge forecasts*. Quarterly Journal of the Royal Meteorological Society. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/qj.3242).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "goessling-2018-probabilistic-verification",
  "type": "article-journal",
  "title": "A probabilistic verification score for contours: Methodology and application to Arctic ice\u2010edge forecasts",
  "author": [
    {
      "given": "Helge",
      "family": "Goessling"
    },
    {
      "given": "Thomas Josef",
      "family": "Jung"
    }
  ],
  "container-title": "Quarterly Journal of the Royal Meteorological Society",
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
  "URL": "https://doi.org/10.1002/qj.3242",
  "DOI": "10.1002/qj.3242"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/qj.3242`, OpenAlex `W2790642504`). Inspected abstract and bibliographic scope (1036 characters of registry abstract text; `61` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `db3f3615aff02fab9f20d32d231fa10c49d650e2cb780ddbba679bc1b0e1fa42`) are staged outside version control under gitignored `literature/downloads/metadata/goessling-2018-probabilistic-verification.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
