---
title: "Comparing predictive accuracy in small samples using fixed‐smoothing asymptotics"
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
reference_key: "coroneo-2020-comparing-predictive-accuracy"
---
# Comparing predictive accuracy in small samples using fixed‐smoothing asymptotics

This record registers and evaluates *Comparing predictive accuracy in small samples using fixed‐smoothing asymptotics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Coroneo, L., & Iacone, F. (2020). *Comparing predictive accuracy in small samples using fixed‐smoothing asymptotics*. Journal of Applied Econometrics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/jae.2756).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "coroneo-2020-comparing-predictive-accuracy",
  "type": "article-journal",
  "title": "Comparing predictive accuracy in small samples using fixed\u2010smoothing asymptotics",
  "author": [
    {
      "given": "Laura",
      "family": "Coroneo"
    },
    {
      "given": "Fabrizio",
      "family": "Iacone"
    }
  ],
  "container-title": "Journal of Applied Econometrics",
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
  "URL": "https://doi.org/10.1002/jae.2756",
  "DOI": "10.1002/jae.2756"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/jae.2756`, OpenAlex `W2579441111`). Inspected abstract and bibliographic scope (701 characters of registry abstract text; `65` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2fea61d574ba1b7867a473b8ffa104566a8c90cf437cdd0c33017554437828da`) are staged outside version control under gitignored `literature/downloads/metadata/coroneo-2020-comparing-predictive-accuracy.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
