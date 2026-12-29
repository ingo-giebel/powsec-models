---
title: "What is the best risk measure in practice? A comparison of standard measures"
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
reference_key: "emmer-2015-what-best-risk"
---
# What is the best risk measure in practice? A comparison of standard measures

This record registers and evaluates *What is the best risk measure in practice? A comparison of standard measures* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Emmer, S., Kratz, M. F., & Tasche, D. (2015). *What is the best risk measure in practice? A comparison of standard measures*. The Journal of Risk. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jor.2015.318).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "emmer-2015-what-best-risk",
  "type": "article-journal",
  "title": "What is the best risk measure in practice? A comparison of standard measures",
  "author": [
    {
      "given": "Susanne",
      "family": "Emmer"
    },
    {
      "given": "Marie F.",
      "family": "Kratz"
    },
    {
      "given": "Dirk",
      "family": "Tasche"
    }
  ],
  "container-title": "The Journal of Risk",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.21314/jor.2015.318",
  "DOI": "10.21314/jor.2015.318"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jor.2015.318`, arXiv `1312.1645`, OpenAlex `W2949333557`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `375` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `297502` bytes, SHA-256 `f400813efc723f3deba09e11a3559018cd142b8d2c58091d8042de44844b8064`) and full registry metadata snapshot (SHA-256 `705625f2c0c5fc6a2e557f4317073fc2ad2e3e99af71631bf299fc1f19d3d0cc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting **M3 Historical-Replay Backtest Harness & Early-Warning Scorecard** across **M1 (Point-in-time vintages), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Provides strictly proper probabilistic scoring rules (CRPS, Brier, logarithmic score), conditional and unconditional tail-risk coverage tests (VaR/Expected Shortfall joint elicitability), predictive accuracy comparison tests, and look-ahead-free point-in-time data-vintage discipline. Pillar methodological boundary: Asymptotic predictive-comparison p-values have finite-sample size distortions over short stress windows (Feb-Dec 2026) with serially correlated overlapping epoch horizons, requiring block-aware inference.
