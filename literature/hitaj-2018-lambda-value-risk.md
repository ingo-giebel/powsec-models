---
title: "Lambda Value at Risk and Regulatory Capital: A Dynamic Approach to Tail Risk"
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
reference_key: "hitaj-2018-lambda-value-risk"
---
# Lambda Value at Risk and Regulatory Capital: A Dynamic Approach to Tail Risk

This record registers and evaluates *Lambda Value at Risk and Regulatory Capital: A Dynamic Approach to Tail Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hitaj, A., Mateus, C., & Peri, I. (2018). *Lambda Value at Risk and Regulatory Capital: A Dynamic Approach to Tail Risk*. Risks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/risks6010017).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hitaj-2018-lambda-value-risk",
  "type": "article-journal",
  "title": "Lambda Value at Risk and Regulatory Capital: A Dynamic Approach to Tail Risk",
  "author": [
    {
      "given": "Asmerilda",
      "family": "Hitaj"
    },
    {
      "given": "Ces\u00e1rio",
      "family": "Mateus"
    },
    {
      "given": "Ilaria",
      "family": "Peri"
    }
  ],
  "container-title": "Risks",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.3390/risks6010017",
  "DOI": "10.3390/risks6010017"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/risks6010017`, OpenAlex `W2601891404`). Inspected abstract and bibliographic scope (772 characters of registry abstract text; `22` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a969c45da72019bd7e49ddf5e07674cb26fadddba59c0562034322a31de94c3a`) are staged outside version control under gitignored `literature/downloads/metadata/hitaj-2018-lambda-value-risk.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
