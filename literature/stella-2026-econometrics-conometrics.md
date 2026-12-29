---
title: "From Econometrics to E.conometrics: Models, Forecasting, and Conditions of Validity"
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
reference_key: "stella-2026-econometrics-conometrics"
---
# From Econometrics to E.conometrics: Models, Forecasting, and Conditions of Validity

This record registers and evaluates *From Econometrics to E.conometrics: Models, Forecasting, and Conditions of Validity* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

La Stella, L. (2026). *From Econometrics to E.conometrics: Models, Forecasting, and Conditions of Validity*. Modern Economy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4236/me.2026.179059).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "stella-2026-econometrics-conometrics",
  "type": "article-journal",
  "title": "From Econometrics to E.conometrics: Models, Forecasting, and Conditions of Validity",
  "author": [
    {
      "given": "Luciana",
      "family": "La Stella"
    }
  ],
  "container-title": "Modern Economy",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.4236/me.2026.179059",
  "DOI": "10.4236/me.2026.179059"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4236/me.2026.179059`, OpenAlex `W7214156945`). Inspected abstract and bibliographic scope (645 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `334454` bytes, SHA-256 `0db80fbaec39965b44178571023452d229a7c36b0c99288f95e12cd3d7abecce`) and full registry metadata snapshot (SHA-256 `8c43260265dbf7e2a4c9d3b29bee772ac69e65ff992114a62968ccf91174beab`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
