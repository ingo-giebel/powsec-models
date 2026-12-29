---
title: "On the sensitivity of machine-learned probabilistic weather forecast models to scale-aware scoring rules"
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
reference_key: "lang-2026-sensitivity-machine-learned"
---
# On the sensitivity of machine-learned probabilistic weather forecast models to scale-aware scoring rules

This record registers and evaluates *On the sensitivity of machine-learned probabilistic weather forecast models to scale-aware scoring rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lang, S. T. K., Leutbecher, M., & Hatfield, S. (2026). *On the sensitivity of machine-learned probabilistic weather forecast models to scale-aware scoring rules*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2607.19161).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lang-2026-sensitivity-machine-learned",
  "type": "report",
  "title": "On the sensitivity of machine-learned probabilistic weather forecast models to scale-aware scoring rules",
  "author": [
    {
      "given": "Simon T. K.",
      "family": "Lang"
    },
    {
      "given": "Martin",
      "family": "Leutbecher"
    },
    {
      "given": "Sam",
      "family": "Hatfield"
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
  "URL": "https://doi.org/10.48550/arxiv.2607.19161",
  "DOI": "10.48550/arxiv.2607.19161"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2607.19161`, arXiv `2607.19161`, OpenAlex `W7170033841`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5369177` bytes, SHA-256 `4de252a87afbf9423494b4b54e124683cbc9bda0f44f8e703606dabd0bec0b0e`) and full registry metadata snapshot (SHA-256 `b94e40422fec3b8fcd6af24216ab56fbcb0cd8fb7bd979a90f98b35363e266f7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
