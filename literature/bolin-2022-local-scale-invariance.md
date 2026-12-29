---
title: "Local scale invariance and robustness of proper scoring rules"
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
reference_key: "bolin-2022-local-scale-invariance"
---
# Local scale invariance and robustness of proper scoring rules

This record registers and evaluates *Local scale invariance and robustness of proper scoring rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bolin, D., & Wallin, J. (2022). *Local scale invariance and robustness of proper scoring rules*. Statistical Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/22-sts864).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bolin-2022-local-scale-invariance",
  "type": "article-journal",
  "title": "Local scale invariance and robustness of proper scoring rules",
  "author": [
    {
      "given": "David",
      "family": "Bolin"
    },
    {
      "given": "Jonas",
      "family": "Wallin"
    }
  ],
  "container-title": "Statistical Science",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1214/22-sts864",
  "DOI": "10.1214/22-sts864"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/22-sts864`, arXiv `1912.05642`, OpenAlex `W3175363845`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `49` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `24b59e82e2d6b9d0d9c892cf8f418ef6e29855bdc22cdada47e639d1d701aa41`) are staged outside version control under gitignored `literature/downloads/metadata/bolin-2022-local-scale-invariance.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
