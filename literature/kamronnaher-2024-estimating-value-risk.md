---
title: "Estimating Value at Risk and Expected Shortfall: A Brief Review and Some New Developments"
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
reference_key: "kamronnaher-2024-estimating-value-risk"
---
# Estimating Value at Risk and Expected Shortfall: A Brief Review and Some New Developments

This record registers and evaluates *Estimating Value at Risk and Expected Shortfall: A Brief Review and Some New Developments* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kamronnaher, K., Bellucco, A., Huang, W. K., & Gallagher, C. (2024). *Estimating Value at Risk and Expected Shortfall: A Brief Review and Some New Developments*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2405.06798).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kamronnaher-2024-estimating-value-risk",
  "type": "report",
  "title": "Estimating Value at Risk and Expected Shortfall: A Brief Review and Some New Developments",
  "author": [
    {
      "given": "Kanon",
      "family": "Kamronnaher"
    },
    {
      "given": "Andrew",
      "family": "Bellucco"
    },
    {
      "given": "Whitney K.",
      "family": "Huang"
    },
    {
      "given": "Colin",
      "family": "Gallagher"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2405.06798",
  "DOI": "10.48550/arxiv.2405.06798"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2405.06798`, arXiv `2405.06798`, OpenAlex `W4396913014`). Inspected abstract and bibliographic scope (1124 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `12974590` bytes, SHA-256 `791ee3d7079f50f2ec0ba0130d83a38ba59d95889b0e1077a12326cb0d301727`) and full registry metadata snapshot (SHA-256 `4478fc02fb7d758bb79de17d7a579606f7c5156c7245252895e95e25a662f29f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
