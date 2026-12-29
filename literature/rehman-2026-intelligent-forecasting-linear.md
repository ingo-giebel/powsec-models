---
title: "Intelligent forecasting in emerging markets: A comparison of AI, linear, and hybrid forecasting models at Pakistan Stock Exchange"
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
reference_key: "rehman-2026-intelligent-forecasting-linear"
---
# Intelligent forecasting in emerging markets: A comparison of AI, linear, and hybrid forecasting models at Pakistan Stock Exchange

This record registers and evaluates *Intelligent forecasting in emerging markets: A comparison of AI, linear, and hybrid forecasting models at Pakistan Stock Exchange* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rehman, M. S. u., & Gul, F. (2026). *Intelligent forecasting in emerging markets: A comparison of AI, linear, and hybrid forecasting models at Pakistan Stock Exchange*. Future Business Journal. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s43093-026-00812-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rehman-2026-intelligent-forecasting-linear",
  "type": "article-journal",
  "title": "Intelligent forecasting in emerging markets: A comparison of AI, linear, and hybrid forecasting models at Pakistan Stock Exchange",
  "author": [
    {
      "given": "Muhammad Saffi ur",
      "family": "Rehman"
    },
    {
      "given": "Faid",
      "family": "Gul"
    }
  ],
  "container-title": "Future Business Journal",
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
  "URL": "https://doi.org/10.1186/s43093-026-00812-x",
  "DOI": "10.1186/s43093-026-00812-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s43093-026-00812-x`, OpenAlex `W7154596376`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1950881` bytes, SHA-256 `82a37fb7cbfa8c1723aedec4fb68f3a6f9ff374bae57e1fb28b0ee19c428ce68`) and full registry metadata snapshot (SHA-256 `14f43a72c1c2d1a06368ebd029fc6aae8f0dc6bf71c736f7cd62242ecbcec6bd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
