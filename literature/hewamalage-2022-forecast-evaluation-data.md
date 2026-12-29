---
title: "Forecast evaluation for data scientists: common pitfalls and best practices"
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
reference_key: "hewamalage-2022-forecast-evaluation-data"
---
# Forecast evaluation for data scientists: common pitfalls and best practices

This record registers and evaluates *Forecast evaluation for data scientists: common pitfalls and best practices* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hewamalage, H., Ackermann, K., & Bergmeir, C. (2022). *Forecast evaluation for data scientists: common pitfalls and best practices*. Data Mining and Knowledge Discovery. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10618-022-00894-5).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hewamalage-2022-forecast-evaluation-data",
  "type": "article-journal",
  "title": "Forecast evaluation for data scientists: common pitfalls and best practices",
  "author": [
    {
      "given": "Hansika",
      "family": "Hewamalage"
    },
    {
      "given": "Klaus",
      "family": "Ackermann"
    },
    {
      "given": "Christoph",
      "family": "Bergmeir"
    }
  ],
  "container-title": "Data Mining and Knowledge Discovery",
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
  "URL": "https://doi.org/10.1007/s10618-022-00894-5",
  "DOI": "10.1007/s10618-022-00894-5"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10618-022-00894-5`, arXiv `2203.10716`, OpenAlex `W4311129667`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `614` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2553990` bytes, SHA-256 `8d138cafe41a7d0ee656e62bf4d80372eabd90af4cce3889f9a55ccae4f7b92a`) and full registry metadata snapshot (SHA-256 `64a3fbf5909ad1613a4ae1e9e79f4e0539c3af0ff7b6c8982da692245e5c5007`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
