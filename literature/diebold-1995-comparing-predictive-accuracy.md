---
title: "Comparing Predictive Accuracy"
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
reference_key: "diebold-1995-comparing-predictive-accuracy"
---
# Comparing Predictive Accuracy

This record registers and evaluates *Comparing Predictive Accuracy* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Diebold, F. X., & Mariano, R. S. (1995). *Comparing Predictive Accuracy*. Journal of Business and Economic Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/07350015.1995.10524599).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "diebold-1995-comparing-predictive-accuracy",
  "type": "article-journal",
  "title": "Comparing Predictive Accuracy",
  "author": [
    {
      "given": "Francis X.",
      "family": "Diebold"
    },
    {
      "given": "Roberto S.",
      "family": "Mariano"
    }
  ],
  "container-title": "Journal of Business and Economic Statistics",
  "issued": {
    "date-parts": [
      [
        1995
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
  "URL": "https://doi.org/10.1080/07350015.1995.10524599",
  "DOI": "10.1080/07350015.1995.10524599"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/07350015.1995.10524599`, OpenAlex `W4291327732`). Inspected abstract and bibliographic scope (495 characters of registry abstract text; `7888` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0a5b88b18a3aaa61a22c728e18965877a4139736e021c72e152c9ce3a33076e5`) are staged outside version control under gitignored `literature/downloads/metadata/diebold-1995-comparing-predictive-accuracy.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Specific anchor note: Diebold & Mariano (1995) JBES asymptotic test for comparing out-of-sample predictive accuracy. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
