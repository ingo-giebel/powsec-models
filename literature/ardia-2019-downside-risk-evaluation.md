---
title: "Downside Risk Evaluation with the R Package GAS"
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
reference_key: "ardia-2019-downside-risk-evaluation"
---
# Downside Risk Evaluation with the R Package GAS

This record registers and evaluates *Downside Risk Evaluation with the R Package GAS* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ardia, D., Boudt, K., & Catania, L. (2019). *Downside Risk Evaluation with the R Package GAS*. The R Journal. Retrieved December 7, 2026, from [primary source](https://doi.org/10.32614/rj-2018-064).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ardia-2019-downside-risk-evaluation",
  "type": "article-journal",
  "title": "Downside Risk Evaluation with the R Package GAS",
  "author": [
    {
      "given": "David",
      "family": "Ardia"
    },
    {
      "given": "Kris",
      "family": "Boudt"
    },
    {
      "given": "Leopoldo",
      "family": "Catania"
    }
  ],
  "container-title": "The R Journal",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.32614/rj-2018-064",
  "DOI": "10.32614/rj-2018-064"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.32614/rj-2018-064`, arXiv `1611.06010`, OpenAlex `W3122576335`). Inspected abstract and bibliographic scope (776 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `328530` bytes, SHA-256 `8571ed3b52b9acc86d0da055c1d18b67ae6668a16349beda98aa4debce449336`) and full registry metadata snapshot (SHA-256 `867328675739fdc02db1b66c51dac02090e091f1bfc8cadec1fb650eb9652556`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
