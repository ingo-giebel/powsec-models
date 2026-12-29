---
title: "Learning Probabilistic Filters with Strictly Proper Scoring Rules"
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
reference_key: "bach-2026-learning-probabilistic-filters"
---
# Learning Probabilistic Filters with Strictly Proper Scoring Rules

This record registers and evaluates *Learning Probabilistic Filters with Strictly Proper Scoring Rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bach, E., Baptista, R., Bröcker, J., Chen, B., & Stuart, A. M. (2026). *Learning Probabilistic Filters with Strictly Proper Scoring Rules*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2606.26497).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bach-2026-learning-probabilistic-filters",
  "type": "report",
  "title": "Learning Probabilistic Filters with Strictly Proper Scoring Rules",
  "author": [
    {
      "given": "Eviatar",
      "family": "Bach"
    },
    {
      "given": "Ricardo",
      "family": "Baptista"
    },
    {
      "given": "Jochen",
      "family": "Br\u00f6cker"
    },
    {
      "given": "Bohan",
      "family": "Chen"
    },
    {
      "given": "Andrew M.",
      "family": "Stuart"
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
  "URL": "https://doi.org/10.48550/arxiv.2606.26497",
  "DOI": "10.48550/arxiv.2606.26497"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2606.26497`, arXiv `2606.26497`, OpenAlex `W7166176883`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `9` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `6164152` bytes, SHA-256 `5178184bc0459cd4d83ec271bbc9226ad3bc6e066296bc858297d51e230c65ef`) and full registry metadata snapshot (SHA-256 `c35d0ff5d2c7c4373f969f4a65a2f99e89f08d312ab233955fdbce109e769e9c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
