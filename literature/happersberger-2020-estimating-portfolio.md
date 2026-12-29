---
title: "Estimating portfolio risk for tail risk protection strategies"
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
reference_key: "happersberger-2020-estimating-portfolio"
---
# Estimating portfolio risk for tail risk protection strategies

This record registers and evaluates *Estimating portfolio risk for tail risk protection strategies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Happersberger, D., Lohre, H., & Nolte, I. (2020). *Estimating portfolio risk for tail risk protection strategies*. European Financial Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/eufm.12256).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "happersberger-2020-estimating-portfolio",
  "type": "article-journal",
  "title": "Estimating portfolio risk for tail risk protection strategies",
  "author": [
    {
      "given": "David",
      "family": "Happersberger"
    },
    {
      "given": "Harald",
      "family": "Lohre"
    },
    {
      "given": "Ingmar",
      "family": "Nolte"
    }
  ],
  "container-title": "European Financial Management",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1111/eufm.12256",
  "DOI": "10.1111/eufm.12256"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/eufm.12256`, OpenAlex `W2735682593`). Inspected abstract and bibliographic scope (778 characters of registry abstract text; `36` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `88def3287b86066c8c0bfb3bada89f84717062132724cc77e3d7991ab0db1082`) are staged outside version control under gitignored `literature/downloads/metadata/happersberger-2020-estimating-portfolio.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
