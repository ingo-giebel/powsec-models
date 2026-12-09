---
title: "Kolmogorov-Smirnov and continuous ranked probability score validation on the Bayesian model averaging for microarray data"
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
reference_key: "astuti-2014-kolmogorov-smirnov-continuous"
---
# Kolmogorov-Smirnov and continuous ranked probability score validation on the Bayesian model averaging for microarray data

This record registers and evaluates *Kolmogorov-Smirnov and continuous ranked probability score validation on the Bayesian model averaging for microarray data* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Astuti, A. B., Iriawan, N., Irhamah, & Kuswanto, H. (2014). *Kolmogorov-Smirnov and continuous ranked probability score validation on the Bayesian model averaging for microarray data*. Applied Mathematical Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.12988/ams.2014.49760).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "astuti-2014-kolmogorov-smirnov-continuous",
  "type": "article-journal",
  "title": "Kolmogorov-Smirnov and continuous ranked probability score validation on the Bayesian model averaging for microarray data",
  "author": [
    {
      "given": "Ani Budi",
      "family": "Astuti"
    },
    {
      "given": "Nur",
      "family": "Iriawan"
    },
    {
      "literal": "Irhamah"
    },
    {
      "given": "Heri",
      "family": "Kuswanto"
    }
  ],
  "container-title": "Applied Mathematical Sciences",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.12988/ams.2014.49760",
  "DOI": "10.12988/ams.2014.49760"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.12988/ams.2014.49760`, OpenAlex `W2516571924`). Inspected abstract and bibliographic scope (777 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `466406` bytes, SHA-256 `186946895a7b5ea5d8263f305b291325d8ec6e7401c11be9665963b5a51940e9`) and full registry metadata snapshot (SHA-256 `2662c972ee1d7e967d11603af3633fb3786373f1bfff1d33f94fc6b2c676ca0d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Out-of-Sample Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
