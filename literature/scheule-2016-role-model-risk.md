---
title: "The role of model risk in extreme value theory for capital adequacy"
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
reference_key: "scheule-2016-role-model-risk"
---
# The role of model risk in extreme value theory for capital adequacy

This record registers and evaluates *The role of model risk in extreme value theory for capital adequacy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Scheule, H., Kellner, R., & Rösch, D. (2016). *The role of model risk in extreme value theory for capital adequacy*. The Journal of Risk. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jor.2016.337).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "scheule-2016-role-model-risk",
  "type": "article-journal",
  "title": "The role of model risk in extreme value theory for capital adequacy",
  "author": [
    {
      "given": "Harald",
      "family": "Scheule"
    },
    {
      "given": "Ralf",
      "family": "Kellner"
    },
    {
      "given": "Daniel",
      "family": "R\u00f6sch"
    }
  ],
  "container-title": "The Journal of Risk",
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
  "URL": "https://doi.org/10.21314/jor.2016.337",
  "DOI": "10.21314/jor.2016.337"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jor.2016.337`, OpenAlex `W3122787393`). Inspected abstract and bibliographic scope (988 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `477992` bytes, SHA-256 `1694c44e79d0345f2c886644cf3650b52fd30354b298de09f4b898289fbc9dec`) and full registry metadata snapshot (SHA-256 `53b60ab69ac5879e4d99f4d975d0c52083a5ec21d0a56dce0fed7ed0253bef4d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
