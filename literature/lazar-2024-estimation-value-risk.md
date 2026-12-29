---
title: "On the estimation of Value-at-Risk and Expected Shortfall at extreme levels"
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
reference_key: "lazar-2024-estimation-value-risk"
---
# On the estimation of Value-at-Risk and Expected Shortfall at extreme levels

This record registers and evaluates *On the estimation of Value-at-Risk and Expected Shortfall at extreme levels* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lazar, E., Pan, J., & Wang, S. (2024). *On the estimation of Value-at-Risk and Expected Shortfall at extreme levels*. Journal of commodity markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jcomm.2024.100391).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lazar-2024-estimation-value-risk",
  "type": "article-journal",
  "title": "On the estimation of Value-at-Risk and Expected Shortfall at extreme levels",
  "author": [
    {
      "given": "Emese",
      "family": "Lazar"
    },
    {
      "given": "Jingqi",
      "family": "Pan"
    },
    {
      "given": "Shixuan",
      "family": "Wang"
    }
  ],
  "container-title": "Journal of commodity markets",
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
  "URL": "https://doi.org/10.1016/j.jcomm.2024.100391",
  "DOI": "10.1016/j.jcomm.2024.100391"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jcomm.2024.100391`, OpenAlex `W4392034105`). Inspected abstract and bibliographic scope (1057 characters of registry abstract text; `19` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dbc950553a3d85aee23c5d4421510d4051a9a1365cb2bbdf3b01cc3cf259cb9a`) are staged outside version control under gitignored `literature/downloads/metadata/lazar-2024-estimation-value-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
