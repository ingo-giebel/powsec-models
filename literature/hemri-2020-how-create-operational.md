---
title: "How to create an operational multi-model of seasonal forecasts?"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "hemri-2020-how-create-operational"
---
# How to create an operational multi-model of seasonal forecasts?

This record registers and evaluates *How to create an operational multi-model of seasonal forecasts?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hemri, S., Bhend, J., Liniger, M. A., Manzanas, R., Siegert, S., Stephenson, D. B., Gutiérrez, J. M., Brookshaw, A., & Doblas-Reyes, F. J. (2020). *How to create an operational multi-model of seasonal forecasts?*. Climate Dynamics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00382-020-05314-2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hemri-2020-how-create-operational",
  "type": "article-journal",
  "title": "How to create an operational multi-model of seasonal forecasts?",
  "author": [
    {
      "given": "Stephan",
      "family": "Hemri"
    },
    {
      "given": "Jonas",
      "family": "Bhend"
    },
    {
      "given": "Mark A.",
      "family": "Liniger"
    },
    {
      "given": "Rodrigo",
      "family": "Manzanas"
    },
    {
      "given": "Stefan",
      "family": "Siegert"
    },
    {
      "given": "David B.",
      "family": "Stephenson"
    },
    {
      "given": "Jos\u00e9 Manuel",
      "family": "Guti\u00e9rrez"
    },
    {
      "given": "Anca",
      "family": "Brookshaw"
    },
    {
      "given": "Francisco Javier",
      "family": "Doblas-Reyes"
    }
  ],
  "container-title": "Climate Dynamics",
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
  "URL": "https://doi.org/10.1007/s00382-020-05314-2",
  "DOI": "10.1007/s00382-020-05314-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00382-020-05314-2`, OpenAlex `W3035936220`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `44` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `7651131` bytes, SHA-256 `99009f12ecee99524dfd39d3e24305922037e7a5b2dce9f25528587ea64f8610`) and full registry metadata snapshot (SHA-256 `b5b86b776f2916dffec469cd84977d9ff97c57e6e19a6d291af6ce924d945c2c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
