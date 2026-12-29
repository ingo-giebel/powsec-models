---
title: "Evaluating forecasts for high-impact events using transformed kernel scores"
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
reference_key: "allen-2022-evaluating-forecasts-high"
---
# Evaluating forecasts for high-impact events using transformed kernel scores

This record registers and evaluates *Evaluating forecasts for high-impact events using transformed kernel scores* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Allen, S., Ginsbourger, D., & Ziegel, J. F. (2022). *Evaluating forecasts for high-impact events using transformed kernel scores*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2202.12732).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "allen-2022-evaluating-forecasts-high",
  "type": "report",
  "title": "Evaluating forecasts for high-impact events using transformed kernel scores",
  "author": [
    {
      "given": "Sam",
      "family": "Allen"
    },
    {
      "given": "David",
      "family": "Ginsbourger"
    },
    {
      "given": "Johanna F.",
      "family": "Ziegel"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2202.12732",
  "DOI": "10.48550/arxiv.2202.12732"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2202.12732`, arXiv `2202.12732`, OpenAlex `W4226217038`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `669851` bytes, SHA-256 `548b035ba8c2153f5edb4cd1fee852e17e6712fcc408e2cc010cabc7f7dc93c0`) and full registry metadata snapshot (SHA-256 `af1f114ba82fbc8fe61f4c202acf79c43b34e100c45aec54b76a2502f2205dc9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
