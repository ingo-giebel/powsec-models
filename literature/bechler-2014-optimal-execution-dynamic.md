---
title: "Optimal Execution with Dynamic Order Flow Imbalance"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bechler-2014-optimal-execution-dynamic"
---
# Optimal Execution with Dynamic Order Flow Imbalance

This record registers and evaluates *Optimal Execution with Dynamic Order Flow Imbalance* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bechler, K., & Ludkovski, M. (2014). *Optimal Execution with Dynamic Order Flow Imbalance*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1409.2618).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bechler-2014-optimal-execution-dynamic",
  "type": "report",
  "title": "Optimal Execution with Dynamic Order Flow Imbalance",
  "author": [
    {
      "given": "Kyle",
      "family": "Bechler"
    },
    {
      "given": "Michael",
      "family": "Ludkovski"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1409.2618",
  "DOI": "10.48550/arxiv.1409.2618"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1409.2618`, arXiv `1409.2618`, OpenAlex `W2951189632`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2446588` bytes, SHA-256 `01c9b991b6dd87701ba57ff84d85c2dc5ab8ff79f6824b623982f420c84baf88`) and full registry metadata snapshot (SHA-256 `e98da7ee97701b44235f4544dcf1270b2fcf0c9569c4fb185436b05849c29100`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `64/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
