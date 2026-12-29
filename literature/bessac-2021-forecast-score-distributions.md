---
title: "Forecast score distributions with imperfect observations"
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
reference_key: "bessac-2021-forecast-score-distributions"
---
# Forecast score distributions with imperfect observations

This record registers and evaluates *Forecast score distributions with imperfect observations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bessac, J., & Naveau, P. (2021). *Forecast score distributions with imperfect observations*. Advances in statistical climatology, meteorology and oceanography. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5194/ascmo-7-53-2021).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bessac-2021-forecast-score-distributions",
  "type": "article-journal",
  "title": "Forecast score distributions with imperfect observations",
  "author": [
    {
      "given": "Julie",
      "family": "Bessac"
    },
    {
      "given": "Philippe",
      "family": "Naveau"
    }
  ],
  "container-title": "Advances in statistical climatology, meteorology and oceanography",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.5194/ascmo-7-53-2021",
  "DOI": "10.5194/ascmo-7-53-2021"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5194/ascmo-7-53-2021`, arXiv `1806.03745`, OpenAlex `W3126842491`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `19` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2076279` bytes, SHA-256 `f14b4bcb4a1db8174397ea33bd6f23bacd83318e8b65c19bdc52be823d0ef3f2`) and full registry metadata snapshot (SHA-256 `a97aa702017a723a1f84de487b09f65eb983c674a05241445cd30a1c6dc22b6c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
