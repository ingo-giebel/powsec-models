---
title: "Forecasting and Oracle Efficient Econometrics"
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
reference_key: "kock-2011-forecasting-oracle-efficient"
---
# Forecasting and Oracle Efficient Econometrics

This record registers and evaluates *Forecasting and Oracle Efficient Econometrics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kock, A. B. (2011). *Forecasting and Oracle Efficient Econometrics*. Aarhus University, School of Economics and Management PhD Theses (2011-4). Retrieved December 7, 2026, from [primary source](https://pure.au.dk/portal/en/publications/68bf3c32-5a2e-4546-9650-6048ca585ba7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kock-2011-forecasting-oracle-efficient",
  "type": "thesis",
  "title": "Forecasting and Oracle Efficient Econometrics",
  "author": [
    {
      "given": "Anders Bredahl",
      "family": "Kock"
    }
  ],
  "container-title": "Aarhus University, School of Economics and Management PhD Theses (2011-4)",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://pure.au.dk/portal/en/publications/68bf3c32-5a2e-4546-9650-6048ca585ba7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W4412322193`). Inspected abstract and bibliographic scope (14 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `677523` bytes, SHA-256 `1490d344d5e4d13a5967ea517fc1b713b3bd5324216794901d09f238240df9a7`) and full registry metadata snapshot (SHA-256 `340fbf34d048de0e51eaf0b1d9dc728bc51a189f97a59aa9f6edaf285a77a265`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
