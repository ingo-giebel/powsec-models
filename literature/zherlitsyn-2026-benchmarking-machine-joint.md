---
title: "Benchmarking Machine Learning and Econometric Models for Joint Value-at-Risk and Expected Shortfall in Mixed Equity and Cryptocurrency Portfolios"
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
reference_key: "zherlitsyn-2026-benchmarking-machine-joint"
---
# Benchmarking Machine Learning and Econometric Models for Joint Value-at-Risk and Expected Shortfall in Mixed Equity and Cryptocurrency Portfolios

This record registers and evaluates *Benchmarking Machine Learning and Econometric Models for Joint Value-at-Risk and Expected Shortfall in Mixed Equity and Cryptocurrency Portfolios* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zherlitsyn, D. M., Kuzheliev, M., Mandra, V., & Mandra, N. (2026). *Benchmarking Machine Learning and Econometric Models for Joint Value-at-Risk and Expected Shortfall in Mixed Equity and Cryptocurrency Portfolios*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm19090720).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zherlitsyn-2026-benchmarking-machine-joint",
  "type": "article-journal",
  "title": "Benchmarking Machine Learning and Econometric Models for Joint Value-at-Risk and Expected Shortfall in Mixed Equity and Cryptocurrency Portfolios",
  "author": [
    {
      "given": "Dmytro M.",
      "family": "Zherlitsyn"
    },
    {
      "given": "Mykhailo",
      "family": "Kuzheliev"
    },
    {
      "given": "Volodymyr",
      "family": "Mandra"
    },
    {
      "given": "Nataliia",
      "family": "Mandra"
    }
  ],
  "container-title": "Journal of risk and financial management",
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
  "URL": "https://doi.org/10.3390/jrfm19090720",
  "DOI": "10.3390/jrfm19090720"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm19090720`, OpenAlex `W7212309708`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `01dad87afb4b834941182b68f6aabb1123e55ffaae54da33815f0e3ce7859136`) are staged outside version control under gitignored `literature/downloads/metadata/zherlitsyn-2026-benchmarking-machine-joint.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
