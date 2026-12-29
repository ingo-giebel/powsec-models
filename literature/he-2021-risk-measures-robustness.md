---
title: "Risk Measures: Robustness, Elicitability, and Backtesting"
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
reference_key: "he-2021-risk-measures-robustness"
---
# Risk Measures: Robustness, Elicitability, and Backtesting

This record registers and evaluates *Risk Measures: Robustness, Elicitability, and Backtesting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, X. D., Kou, S., & Peng, X. (2021). *Risk Measures: Robustness, Elicitability, and Backtesting*. Annual Review of Statistics and Its Application. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1146/annurev-statistics-030718-105122).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2021-risk-measures-robustness",
  "type": "article-journal",
  "title": "Risk Measures: Robustness, Elicitability, and Backtesting",
  "author": [
    {
      "given": "Xue Dong",
      "family": "He"
    },
    {
      "given": "Steven",
      "family": "Kou"
    },
    {
      "given": "Xianhua",
      "family": "Peng"
    }
  ],
  "container-title": "Annual Review of Statistics and Its Application",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1146/annurev-statistics-030718-105122",
  "DOI": "10.1146/annurev-statistics-030718-105122"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1146/annurev-statistics-030718-105122`, OpenAlex `W3205940110`). Inspected abstract and bibliographic scope (920 characters of registry abstract text; `44` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a8d70fd03d1825f5c0f9a2f831d65766282fde35dd3bc2b6d296086c2821de04`) are staged outside version control under gitignored `literature/downloads/metadata/he-2021-risk-measures-robustness.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
