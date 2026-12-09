---
title: "A framework for evaluating epidemic forecasts"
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
reference_key: "tabataba-2017-framework-evaluating"
---
# A framework for evaluating epidemic forecasts

This record registers and evaluates *A framework for evaluating epidemic forecasts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tabataba, F. S., Chakraborty, P., Ramakrishnan, N., Venkatramanan, S., Chen, J., Lewis, B. L., & Marathe, M. V. (2017). *A framework for evaluating epidemic forecasts*. BMC Infectious Diseases. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s12879-017-2365-1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tabataba-2017-framework-evaluating",
  "type": "article-journal",
  "title": "A framework for evaluating epidemic forecasts",
  "author": [
    {
      "given": "Farzaneh Sadat",
      "family": "Tabataba"
    },
    {
      "given": "Prithwish",
      "family": "Chakraborty"
    },
    {
      "given": "Naren",
      "family": "Ramakrishnan"
    },
    {
      "given": "Srinivasan",
      "family": "Venkatramanan"
    },
    {
      "given": "Jiangzhuo",
      "family": "Chen"
    },
    {
      "given": "Bryan Leroy",
      "family": "Lewis"
    },
    {
      "given": "Madhav V.",
      "family": "Marathe"
    }
  ],
  "container-title": "BMC Infectious Diseases",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1186/s12879-017-2365-1",
  "DOI": "10.1186/s12879-017-2365-1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s12879-017-2365-1`, arXiv `1703.09828`, OpenAlex `W2605050187`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `72` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fee6a6da996a554c13d35077fed8badc1bb1552d2a6c123d28e36d67858a0b59`) are staged outside version control under gitignored `literature/downloads/metadata/tabataba-2017-framework-evaluating.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
