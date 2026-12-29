---
title: "Probabilistic solar forecasting: Benchmarks, post-processing, verification"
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
reference_key: "gneiting-2023-probabilistic-solar-post"
---
# Probabilistic solar forecasting: Benchmarks, post-processing, verification

This record registers and evaluates *Probabilistic solar forecasting: Benchmarks, post-processing, verification* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gneiting, T., Lerch, S., & Schulz, B. (2023). *Probabilistic solar forecasting: Benchmarks, post-processing, verification*. Solar Energy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.solener.2022.12.054).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gneiting-2023-probabilistic-solar-post",
  "type": "article-journal",
  "title": "Probabilistic solar forecasting: Benchmarks, post-processing, verification",
  "author": [
    {
      "given": "Tilmann",
      "family": "Gneiting"
    },
    {
      "given": "Sebastian",
      "family": "Lerch"
    },
    {
      "given": "Benedikt",
      "family": "Schulz"
    }
  ],
  "container-title": "Solar Energy",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.solener.2022.12.054",
  "DOI": "10.1016/j.solener.2022.12.054"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.solener.2022.12.054`, OpenAlex `W4320168704`). Inspected abstract and bibliographic scope (911 characters of registry abstract text; `91` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a5628e3516377686e347b000644bd53a3e2a1254fce40b4f15cf191a547ca5ee`) are staged outside version control under gitignored `literature/downloads/metadata/gneiting-2023-probabilistic-solar-post.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
