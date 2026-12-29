---
title: "Decompositions of the mean continuous ranked probability score"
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
reference_key: "arnold-2024-decompositions-mean-continuous"
---
# Decompositions of the mean continuous ranked probability score

This record registers and evaluates *Decompositions of the mean continuous ranked probability score* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Arnold, S., Walz, E., Ziegel, J. F., & Gneiting, T. (2024). *Decompositions of the mean continuous ranked probability score*. Electronic Journal of Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/24-ejs2316).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "arnold-2024-decompositions-mean-continuous",
  "type": "article-journal",
  "title": "Decompositions of the mean continuous ranked probability score",
  "author": [
    {
      "given": "Sebastian",
      "family": "Arnold"
    },
    {
      "given": "Eva\u2010Maria",
      "family": "Walz"
    },
    {
      "given": "Johanna F.",
      "family": "Ziegel"
    },
    {
      "given": "Tilmann",
      "family": "Gneiting"
    }
  ],
  "container-title": "Electronic Journal of Statistics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1214/24-ejs2316",
  "DOI": "10.1214/24-ejs2316"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/24-ejs2316`, arXiv `2311.14122`, OpenAlex `W4404826731`). Inspected abstract and bibliographic scope (1186 characters of registry abstract text; `41` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `af56a30fceb6f955c1b89995031292a7a211f5ef48915b26c9314f4fcc5ee6f5`) are staged outside version control under gitignored `literature/downloads/metadata/arnold-2024-decompositions-mean-continuous.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
