---
title: "Semi-nonparametric risk assessment with cryptocurrencies"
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
reference_key: "jim-2021-semi-nonparametric-risk"
---
# Semi-nonparametric risk assessment with cryptocurrencies

This record registers and evaluates *Semi-nonparametric risk assessment with cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jiménez, I., Mora‐Valencia, A., & Perote, J. (2021). *Semi-nonparametric risk assessment with cryptocurrencies*. Research in International Business and Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ribaf.2021.101567).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jim-2021-semi-nonparametric-risk",
  "type": "article-journal",
  "title": "Semi-nonparametric risk assessment with cryptocurrencies",
  "author": [
    {
      "given": "In\u00e9s",
      "family": "Jim\u00e9nez"
    },
    {
      "given": "Andr\u00e9s",
      "family": "Mora\u2010Valencia"
    },
    {
      "given": "Javier",
      "family": "Perote"
    }
  ],
  "container-title": "Research in International Business and Finance",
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
  "URL": "https://doi.org/10.1016/j.ribaf.2021.101567",
  "DOI": "10.1016/j.ribaf.2021.101567"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ribaf.2021.101567`, OpenAlex `W3211033553`). Inspected abstract and bibliographic scope (967 characters of registry abstract text; `20` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ec195d9ce8afce7c674b698a319a1d9cd8edc61d85fe80805c76107afbebb3f3`) are staged outside version control under gitignored `literature/downloads/metadata/jim-2021-semi-nonparametric-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
