---
title: "Encompassing Tests for Value at Risk and Expected Shortfall Multistep Forecasts Based on Inference on the Boundary"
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
reference_key: "dimitriadis-2021-encompassing-tests-value"
---
# Encompassing Tests for Value at Risk and Expected Shortfall Multistep Forecasts Based on Inference on the Boundary

This record registers and evaluates *Encompassing Tests for Value at Risk and Expected Shortfall Multistep Forecasts Based on Inference on the Boundary* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dimitriadis, T., Liu, X., & Schnaitmann, J. (2021). *Encompassing Tests for Value at Risk and Expected Shortfall Multistep Forecasts Based on Inference on the Boundary*. Journal of Financial Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/jjfinec/nbab004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dimitriadis-2021-encompassing-tests-value",
  "type": "article-journal",
  "title": "Encompassing Tests for Value at Risk and Expected Shortfall Multistep Forecasts Based on Inference on the Boundary",
  "author": [
    {
      "given": "Timo",
      "family": "Dimitriadis"
    },
    {
      "given": "Xiaochun",
      "family": "Liu"
    },
    {
      "given": "Julie",
      "family": "Schnaitmann"
    }
  ],
  "container-title": "Journal of Financial Econometrics",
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
  "URL": "https://doi.org/10.1093/jjfinec/nbab004",
  "DOI": "10.1093/jjfinec/nbab004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/jjfinec/nbab004`, arXiv `2009.07341`, OpenAlex `W3087737345`). Inspected abstract and bibliographic scope (847 characters of registry abstract text; `17` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `986394` bytes, SHA-256 `8724fb889f52a4f70462d9ca9432b347defb9cc8f5087c9176ffba6fdc03f98c`) and full registry metadata snapshot (SHA-256 `4338a57cbe7efe107b3f346abbf62f964354a34ade6f9ff2b732642a1a7e3c5e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
