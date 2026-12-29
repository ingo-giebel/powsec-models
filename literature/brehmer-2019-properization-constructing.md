---
title: "Properization: constructing proper scoring rules via Bayes acts"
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
reference_key: "brehmer-2019-properization-constructing"
---
# Properization: constructing proper scoring rules via Bayes acts

This record registers and evaluates *Properization: constructing proper scoring rules via Bayes acts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brehmer, J. R., & Gneiting, T. (2019). *Properization: constructing proper scoring rules via Bayes acts*. Annals of the Institute of Statistical Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10463-019-00705-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brehmer-2019-properization-constructing",
  "type": "article-journal",
  "title": "Properization: constructing proper scoring rules via Bayes acts",
  "author": [
    {
      "given": "Jonas R.",
      "family": "Brehmer"
    },
    {
      "given": "Tilmann",
      "family": "Gneiting"
    }
  ],
  "container-title": "Annals of the Institute of Statistical Mathematics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1007/s10463-019-00705-7",
  "DOI": "10.1007/s10463-019-00705-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10463-019-00705-7`, arXiv `1806.07144`, OpenAlex `W2887259861`). Inspected registry bibliographic record, venue classification, and citation metadata (`19` recorded citations at verification). A verified local artifact (`application/pdf`, `341835` bytes, SHA-256 `52b11274ab0f105d5f8c2c2ca2770a9bea58a1dbb0d1f74eee34ffe856f4156f`) and full registry metadata snapshot (SHA-256 `2e90fe4c577df6c4b573abd972ca6b0eb1f551217027a8a702490248cb3d9ddd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
