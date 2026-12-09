---
title: "Qualitative Forecast Evaluation: A Comparison of Two Performance Measures"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "mcintosh-1992-qualitative-forecast-two"
---
# Qualitative Forecast Evaluation: A Comparison of Two Performance Measures

This record registers and evaluates *Qualitative Forecast Evaluation: A Comparison of Two Performance Measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

McIntosh, C. S., & Dorfman, J. H. (1992). *Qualitative Forecast Evaluation: A Comparison of Two Performance Measures*. American Journal of Agricultural Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2307/1243005).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mcintosh-1992-qualitative-forecast-two",
  "type": "article-journal",
  "title": "Qualitative Forecast Evaluation: A Comparison of Two Performance Measures",
  "author": [
    {
      "given": "Christopher S.",
      "family": "McIntosh"
    },
    {
      "given": "Jeffrey H.",
      "family": "Dorfman"
    }
  ],
  "container-title": "American Journal of Agricultural Economics",
  "issued": {
    "date-parts": [
      [
        1992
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
  "URL": "https://doi.org/10.2307/1243005",
  "DOI": "10.2307/1243005"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2307/1243005`, OpenAlex `W1995275129`). Inspected abstract and bibliographic scope (701 characters of registry abstract text; `77` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2427807` bytes, SHA-256 `45d2fb5d15b2e4acfe1b33a6a88c9003537a9e039c98a606dbbf74b455966e0c`) and full registry metadata snapshot (SHA-256 `0c80e7fa9a3ce88abbf54d58f3e80500657ae8f61820d8ee456c6f58389e5f2b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
