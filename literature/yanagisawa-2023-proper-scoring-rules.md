---
title: "Proper Scoring Rules for Survival Analysis"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "yanagisawa-2023-proper-scoring-rules"
---
# Proper Scoring Rules for Survival Analysis

This record registers and evaluates *Proper Scoring Rules for Survival Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yanagisawa, H. (2023). *Proper Scoring Rules for Survival Analysis*. International Conference on Machine Learning. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2305.00621).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yanagisawa-2023-proper-scoring-rules",
  "type": "paper-conference",
  "title": "Proper Scoring Rules for Survival Analysis",
  "author": [
    {
      "given": "Hiroki",
      "family": "Yanagisawa"
    }
  ],
  "container-title": "International Conference on Machine Learning",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.48550/arxiv.2305.00621",
  "DOI": "10.48550/arxiv.2305.00621"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2305.00621`, arXiv `2305.00621`, OpenAlex `W4367694515`). Inspected abstract and bibliographic scope (761 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `422928` bytes, SHA-256 `47336bb034196ba0f14181ece2a8cf5e7243a548f71464df5e1c54152c582dbb`) and full registry metadata snapshot (SHA-256 `79c626607f10511009a96d5097b26915506bd795fdf3178ed59ed42ce73af561`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: International Conference on Machine Learning (ICML 2023, Proceedings of Machine Learning Research); the registry DOI `10.48550/arxiv.2305.00621` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
