---
title: "Understanding forecast verification statistics"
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
reference_key: "mason-2008-understanding-forecast"
---
# Understanding forecast verification statistics

This record registers and evaluates *Understanding forecast verification statistics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mason, S. J. (2008). *Understanding forecast verification statistics*. Meteorological Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/met.51).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mason-2008-understanding-forecast",
  "type": "article-journal",
  "title": "Understanding forecast verification statistics",
  "author": [
    {
      "given": "Simon J.",
      "family": "Mason"
    }
  ],
  "container-title": "Meteorological Applications",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://doi.org/10.1002/met.51",
  "DOI": "10.1002/met.51"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/met.51`, OpenAlex `W2091442374`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `98` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8060223960fb1f9c5edcef97b4b411b6b8e71379e1a2bb67cd84883d59cfb7dc`) are staged outside version control under gitignored `literature/downloads/metadata/mason-2008-understanding-forecast.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
