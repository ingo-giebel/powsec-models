---
title: "Combining (near) real-time and historic marine mammal information for sonar risk assessment forecasting and backtesting"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "day-2026-combining-near-real"
---
# Combining (near) real-time and historic marine mammal information for sonar risk assessment forecasting and backtesting

This record registers and evaluates *Combining (near) real-time and historic marine mammal information for sonar risk assessment forecasting and backtesting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Day, A. C. (2026). *Combining (near) real-time and historic marine mammal information for sonar risk assessment forecasting and backtesting*. Stochastic Environmental Research and Risk Assessment. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s00477-025-03158-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "day-2026-combining-near-real",
  "type": "article-journal",
  "title": "Combining (near) real-time and historic marine mammal information for sonar risk assessment forecasting and backtesting",
  "author": [
    {
      "given": "Andrew C.",
      "family": "Day"
    }
  ],
  "container-title": "Stochastic Environmental Research and Risk Assessment",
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
  "URL": "https://doi.org/10.1007/s00477-025-03158-y",
  "DOI": "10.1007/s00477-025-03158-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s00477-025-03158-y`, OpenAlex `W7161146245`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3645477` bytes, SHA-256 `da6ed96563c9623b1fece73663a8348fcdb14c5845604b8d4da2b640baf5b47d`) and full registry metadata snapshot (SHA-256 `3b371490a13147cc997b1519e76760b71e0b8c82a85a3cd610ddfc21fde904a8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
