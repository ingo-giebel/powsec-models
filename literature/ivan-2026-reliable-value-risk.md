---
title: "Reliable value at risk estimation with conformal prediction"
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
reference_key: "ivan-2026-reliable-value-risk"
---
# Reliable value at risk estimation with conformal prediction

This record registers and evaluates *Reliable value at risk estimation with conformal prediction* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ivančević, M., Nguyen, K. A., & Luo, Z. (2026). *Reliable value at risk estimation with conformal prediction*. Risk Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1057/s41283-026-00243-6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ivan-2026-reliable-value-risk",
  "type": "article-journal",
  "title": "Reliable value at risk estimation with conformal prediction",
  "author": [
    {
      "given": "Milo",
      "family": "Ivan\u010devi\u0107"
    },
    {
      "given": "Khuong An",
      "family": "Nguyen"
    },
    {
      "given": "Zhiyuan",
      "family": "Luo"
    }
  ],
  "container-title": "Risk Management",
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
  "URL": "https://doi.org/10.1057/s41283-026-00243-6",
  "DOI": "10.1057/s41283-026-00243-6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1057/s41283-026-00243-6`, OpenAlex `W7204994188`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4217914` bytes, SHA-256 `1ebad4e7c3ef203cdd6d9e7bf604681ca550c867f8745bf050dd454c40a767be`) and full registry metadata snapshot (SHA-256 `f79b8c341e4bc1bf27ad734f6ed9c4f2c69d7c39d0ecf082a69651b0123151de`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
