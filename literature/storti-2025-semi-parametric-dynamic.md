---
title: "A semi-parametric dynamic conditional correlation framework for risk forecasting"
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
reference_key: "storti-2025-semi-parametric-dynamic"
---
# A semi-parametric dynamic conditional correlation framework for risk forecasting

This record registers and evaluates *A semi-parametric dynamic conditional correlation framework for risk forecasting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Storti, G., & Wang, C. (2025). *A semi-parametric dynamic conditional correlation framework for risk forecasting*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2024.2446740).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "storti-2025-semi-parametric-dynamic",
  "type": "article-journal",
  "title": "A semi-parametric dynamic conditional correlation framework for risk forecasting",
  "author": [
    {
      "given": "Giuseppe",
      "family": "Storti"
    },
    {
      "given": "Chao",
      "family": "Wang"
    }
  ],
  "container-title": "Quantitative Finance",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1080/14697688.2024.2446740",
  "DOI": "10.1080/14697688.2024.2446740"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2024.2446740`, arXiv `2207.04595`, OpenAlex `W4406600320`). Inspected abstract and bibliographic scope (950 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `847984` bytes, SHA-256 `c1cb69dcc571471e5c9a18c6c293d069f189c8bf2984dbd6470ff9094de3f621`) and full registry metadata snapshot (SHA-256 `2b07927b7ec52e95d8edc9464df739b494f3acb2e0802baad99e438525f7fce0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
