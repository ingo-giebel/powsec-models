---
title: "Proper Scoring Rules for Estimation and Forecast Evaluation"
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
reference_key: "waghmare-2025-proper-scoring-rules"
---
# Proper Scoring Rules for Estimation and Forecast Evaluation

This record registers and evaluates *Proper Scoring Rules for Estimation and Forecast Evaluation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Waghmare, K., & Ziegel, J. F. (2025). *Proper Scoring Rules for Estimation and Forecast Evaluation*. Annual Review of Statistics and Its Application. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1146/annurev-statistics-042424-050626).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "waghmare-2025-proper-scoring-rules",
  "type": "article-journal",
  "title": "Proper Scoring Rules for Estimation and Forecast Evaluation",
  "author": [
    {
      "given": "Kartik",
      "family": "Waghmare"
    },
    {
      "given": "Johanna F.",
      "family": "Ziegel"
    }
  ],
  "container-title": "Annual Review of Statistics and Its Application",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1146/annurev-statistics-042424-050626",
  "DOI": "10.1146/annurev-statistics-042424-050626"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1146/annurev-statistics-042424-050626`, arXiv `2504.01781`, OpenAlex `W4416184655`). Inspected abstract and bibliographic scope (545 characters of registry abstract text; `57` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `eba0dcf1416b9d21ef655ba5ee7ac85d1f24380da43a1bae04428807c8be4220`) are staged outside version control under gitignored `literature/downloads/metadata/waghmare-2025-proper-scoring-rules.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
