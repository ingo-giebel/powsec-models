---
title: "Evaluating the discrimination ability of proper multi-variate scoring rules"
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
reference_key: "alexander-2022-evaluating-discrimination"
---
# Evaluating the discrimination ability of proper multi-variate scoring rules

This record registers and evaluates *Evaluating the discrimination ability of proper multi-variate scoring rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alexander, C., Coulon, M., Han, Y., & Meng, X. (2022). *Evaluating the discrimination ability of proper multi-variate scoring rules*. Annals of Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10479-022-04611-9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alexander-2022-evaluating-discrimination",
  "type": "article-journal",
  "title": "Evaluating the discrimination ability of proper multi-variate scoring rules",
  "author": [
    {
      "given": "Carol",
      "family": "Alexander"
    },
    {
      "given": "Michael",
      "family": "Coulon"
    },
    {
      "given": "Y.",
      "family": "Han"
    },
    {
      "given": "X.",
      "family": "Meng"
    }
  ],
  "container-title": "Annals of Operations Research",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1007/s10479-022-04611-9",
  "DOI": "10.1007/s10479-022-04611-9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10479-022-04611-9`, arXiv `2101.12693`, OpenAlex `W3128505591`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `33` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2520394` bytes, SHA-256 `957589d05e48cf0c8b0410d5065d40babdccae860f142cbff226f163209ce854`) and full registry metadata snapshot (SHA-256 `79e2f2854561ee9108c29f6fc036019c3acbc1c1237878e7d6bc438371e743fa`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
