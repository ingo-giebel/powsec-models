---
title: "Tests of Conditional Predictive Ability"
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
reference_key: "giacomini-2006-tests-conditional-predictive"
---
# Tests of Conditional Predictive Ability

This record registers and evaluates *Tests of Conditional Predictive Ability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giacomini, R., & White, H. (2006). *Tests of Conditional Predictive Ability*. Econometrica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1468-0262.2006.00718.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "giacomini-2006-tests-conditional-predictive",
  "type": "article-journal",
  "title": "Tests of Conditional Predictive Ability",
  "author": [
    {
      "given": "Raffaella",
      "family": "Giacomini"
    },
    {
      "given": "Halbert",
      "family": "White"
    }
  ],
  "container-title": "Econometrica",
  "issued": {
    "date-parts": [
      [
        2006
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
  "URL": "https://doi.org/10.1111/j.1468-0262.2006.00718.x",
  "DOI": "10.1111/j.1468-0262.2006.00718.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1468-0262.2006.00718.x`, OpenAlex `W2135150595`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2003` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `657408` bytes, SHA-256 `712ea4b631759231a36a7c6680131a4ce65d1500da5ebb7135e56989d85be2df`) and full registry metadata snapshot (SHA-256 `4daad903300d6b99a826626f684df525a552325c9f1993b7fd2ec5ad868a843b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Giacomini & White (2006) conditional predictive ability tests for point-in-time out-of-sample forecast comparison under finite estimation windows. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
