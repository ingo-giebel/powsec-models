---
title: "Conditional Extreme Market Risk Forecasting from Intraday Return Curves"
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
reference_key: "chaouch-2026-conditional-extreme-market"
---
# Conditional Extreme Market Risk Forecasting from Intraday Return Curves

This record registers and evaluates *Conditional Extreme Market Risk Forecasting from Intraday Return Curves* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chaouch, M., & Bouchentouf, A. A. (2026). *Conditional Extreme Market Risk Forecasting from Intraday Return Curves*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2611.38974).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chaouch-2026-conditional-extreme-market",
  "type": "report",
  "title": "Conditional Extreme Market Risk Forecasting from Intraday Return Curves",
  "author": [
    {
      "given": "Mohamed",
      "family": "Chaouch"
    },
    {
      "given": "Amina Angelika",
      "family": "Bouchentouf"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2611.38974",
  "DOI": "10.48550/arxiv.2611.38974"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2611.38974`, arXiv `2611.38974`, OpenAlex `W7241998261`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1078862` bytes, SHA-256 `17152805e456bad17e9933ff5901ff55f5b00168b2bb769d918ed7790db91c5f`) and full registry metadata snapshot (SHA-256 `da9d42072a13b80b117f285325e8b72e981e375d7d6846f8bd25158dbcc9cb79`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
