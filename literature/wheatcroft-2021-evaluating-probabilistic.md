---
title: "Evaluating probabilistic forecasts of football matches: the case against the ranked probability score"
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
reference_key: "wheatcroft-2021-evaluating-probabilistic"
---
# Evaluating probabilistic forecasts of football matches: the case against the ranked probability score

This record registers and evaluates *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wheatcroft, E. (2021). *Evaluating probabilistic forecasts of football matches: the case against the ranked probability score*. Journal of Quantitative Analysis in Sports. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1515/jqas-2019-0089).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wheatcroft-2021-evaluating-probabilistic",
  "type": "article-journal",
  "title": "Evaluating probabilistic forecasts of football matches: the case against the ranked probability score",
  "author": [
    {
      "given": "Edward",
      "family": "Wheatcroft"
    }
  ],
  "container-title": "Journal of Quantitative Analysis in Sports",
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
  "URL": "https://doi.org/10.1515/jqas-2019-0089",
  "DOI": "10.1515/jqas-2019-0089"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1515/jqas-2019-0089`, arXiv `1908.08980`, OpenAlex `W2969793176`). Inspected abstract and bibliographic scope (1195 characters of registry abstract text; `36` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5576dd0404a0f5aaeaf8363f9e9a7b6bf081e0e36e65eb7e5df76995460bccf0`) are staged outside version control under gitignored `literature/downloads/metadata/wheatcroft-2021-evaluating-probabilistic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
