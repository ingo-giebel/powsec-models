---
title: "Validation of point process predictions with proper scoring rules"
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
reference_key: "heinrich-2024-validation-point-process"
---
# Validation of point process predictions with proper scoring rules

This record registers and evaluates *Validation of point process predictions with proper scoring rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Heinrich-Mertsching, C., Thorarinsdottir, T. L., Guttorp, P. M., & Schneider, M. (2024). *Validation of point process predictions with proper scoring rules*. Scandinavian Journal of Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/sjos.12736).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "heinrich-2024-validation-point-process",
  "type": "article-journal",
  "title": "Validation of point process predictions with proper scoring rules",
  "author": [
    {
      "given": "Claudio",
      "family": "Heinrich-Mertsching"
    },
    {
      "given": "Thordis Linda",
      "family": "Thorarinsdottir"
    },
    {
      "given": "Peter M.",
      "family": "Guttorp"
    },
    {
      "given": "Max",
      "family": "Schneider"
    }
  ],
  "container-title": "Scandinavian Journal of Statistics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1111/sjos.12736",
  "DOI": "10.1111/sjos.12736"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/sjos.12736`, arXiv `2110.11803`, OpenAlex `W3208515759`). Inspected abstract and bibliographic scope (978 characters of registry abstract text; `14` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `828329` bytes, SHA-256 `bffe4f3096fdc3d628b68ef82de93661c16c636986a57c57a1ba305bc18408e2`) and full registry metadata snapshot (SHA-256 `8206616c3a02ac83204ca2349a4c7507e60cf5770537655af011c4fb2c8abaae`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
