---
title: "Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "alberge-2024-teaching-models-survive"
---
# Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks

This record registers and evaluates *Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alberge, J., Maladière, V., Grisel, O., Abécassis, J., & Varoquaux, G. P. (2024). *Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2406.14085).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alberge-2024-teaching-models-survive",
  "type": "report",
  "title": "Teaching Models To Survive: Proper Scoring Rule and Stochastic Optimization with Competing Risks",
  "author": [
    {
      "given": "Julie",
      "family": "Alberge"
    },
    {
      "given": "Vincent",
      "family": "Maladi\u00e8re"
    },
    {
      "given": "Olivier",
      "family": "Grisel"
    },
    {
      "given": "J.",
      "family": "Ab\u00e9cassis"
    },
    {
      "given": "Gael P.",
      "family": "Varoquaux"
    }
  ],
  "container-title": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2406.14085",
  "DOI": "10.48550/arxiv.2406.14085"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2406.14085`, arXiv `2406.14085`, OpenAlex `W4399836283`). Inspected abstract and bibliographic scope (898 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1874822` bytes, SHA-256 `5c1d1d138a1757a4de9dd3d752648c8501bbdaa759a54a65afdde7dc0e7b25da`) and full registry metadata snapshot (SHA-256 `399b544951de5c56a13e32dc1d9671d8fcd16cdeacd81f0c58d97bca6e416a38`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
