---
title: "Mixed-frequency quantile regressions to forecast value-at-risk and expected shortfall"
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
reference_key: "candila-2023-mixed-frequency-quantile"
---
# Mixed-frequency quantile regressions to forecast value-at-risk and expected shortfall

This record registers and evaluates *Mixed-frequency quantile regressions to forecast value-at-risk and expected shortfall* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Candila, V., Gallo, G. M., & Petrella, L. (2023). *Mixed-frequency quantile regressions to forecast value-at-risk and expected shortfall*. Annals of Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10479-023-05370-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "candila-2023-mixed-frequency-quantile",
  "type": "article-journal",
  "title": "Mixed-frequency quantile regressions to forecast value-at-risk and expected shortfall",
  "author": [
    {
      "given": "Vincenzo",
      "family": "Candila"
    },
    {
      "given": "Giampiero M.",
      "family": "Gallo"
    },
    {
      "given": "Lea",
      "family": "Petrella"
    }
  ],
  "container-title": "Annals of Operations Research",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1007/s10479-023-05370-x",
  "DOI": "10.1007/s10479-023-05370-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10479-023-05370-x`, arXiv `2011.00552`, OpenAlex `W4377041593`). Inspected abstract and bibliographic scope (1080 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `767443` bytes, SHA-256 `5871b446b7957f96d1bbfeffb60509b517c41ce02735b7ed6a11c79dc4a6e8c9`) and full registry metadata snapshot (SHA-256 `784ad9b635c9415fd36df88c872cbc2230cee18c44c75c4fe014cc552502313e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
