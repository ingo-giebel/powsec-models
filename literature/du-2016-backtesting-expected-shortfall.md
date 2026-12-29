---
title: "Backtesting Expected Shortfall: Accounting for Tail Risk"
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
reference_key: "du-2016-backtesting-expected-shortfall"
---
# Backtesting Expected Shortfall: Accounting for Tail Risk

This record registers and evaluates *Backtesting Expected Shortfall: Accounting for Tail Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Du, Z., & Escanciano, J. C. (2016). *Backtesting Expected Shortfall: Accounting for Tail Risk*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2015.2342).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "du-2016-backtesting-expected-shortfall",
  "type": "article-journal",
  "title": "Backtesting Expected Shortfall: Accounting for Tail Risk",
  "author": [
    {
      "given": "Zaichao",
      "family": "Du"
    },
    {
      "given": "Juan Carlos",
      "family": "Escanciano"
    }
  ],
  "container-title": "Management Science",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1287/mnsc.2015.2342",
  "DOI": "10.1287/mnsc.2015.2342"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2015.2342`, OpenAlex `W3123227637`). Inspected abstract and bibliographic scope (1188 characters of registry abstract text; `230` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1078875` bytes, SHA-256 `d255590e3fef599710c1e1d4e83777efa47feeb518adbbfe4ad0f934d4135dfd`) and full registry metadata snapshot (SHA-256 `ac22d8d9f05e89784f96390272911da945f8d1f3514af2d0227058b915dff93c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
