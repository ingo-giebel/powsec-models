---
title: "Proper Scoring Rules, Gradients, Divergences, and Entropies for Paths and Time Series"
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
reference_key: "bonnier-2024-proper-scoring-rules"
---
# Proper Scoring Rules, Gradients, Divergences, and Entropies for Paths and Time Series

This record registers and evaluates *Proper Scoring Rules, Gradients, Divergences, and Entropies for Paths and Time Series* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bonnier, P., & Oberhauser, H. (2024). *Proper Scoring Rules, Gradients, Divergences, and Entropies for Paths and Time Series*. Bayesian Analysis. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/24-ba1435).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bonnier-2024-proper-scoring-rules",
  "type": "article-journal",
  "title": "Proper Scoring Rules, Gradients, Divergences, and Entropies for Paths and Time Series",
  "author": [
    {
      "given": "Patric",
      "family": "Bonnier"
    },
    {
      "given": "Harald",
      "family": "Oberhauser"
    }
  ],
  "container-title": "Bayesian Analysis",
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
  "URL": "https://doi.org/10.1214/24-ba1435",
  "DOI": "10.1214/24-ba1435"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/24-ba1435`, arXiv `2111.06314`, OpenAlex `W3211493623`). Inspected abstract and bibliographic scope (579 characters of registry abstract text; `12` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f513d23be9ea1d0d44004e5530b0cd3e6f6fb18b71fdd6bda568f176ddd0e6e9`) are staged outside version control under gitignored `literature/downloads/metadata/bonnier-2024-proper-scoring-rules.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
