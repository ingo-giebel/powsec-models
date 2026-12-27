---
title: "Order Flows and Limit Order Book Resiliency on the Meso-Scale"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bechler-2017-order-flows-limit"
---
# Order Flows and Limit Order Book Resiliency on the Meso-Scale

This record registers and evaluates *Order Flows and Limit Order Book Resiliency on the Meso-Scale* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bechler, K., & Ludkovski, M. (2017). *Order Flows and Limit Order Book Resiliency on the Meso-Scale*. Market Microstructure and Liquidity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/s2382626618500065).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bechler-2017-order-flows-limit",
  "type": "article-journal",
  "title": "Order Flows and Limit Order Book Resiliency on the Meso-Scale",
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
  "container-title": "Market Microstructure and Liquidity",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1142/s2382626618500065",
  "DOI": "10.1142/s2382626618500065"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s2382626618500065`, arXiv `1708.02715`, OpenAlex `W2743222375`). Inspected abstract and bibliographic scope (1115 characters of registry abstract text; `11` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `9067019` bytes, SHA-256 `f68f3ba2c232d514e3e7af3617e366d1077d0c8de225f4b242e3f6b3c5accd09`) and full registry metadata snapshot (SHA-256 `0799a056a80ba86fab506c1769eeda5fbd0d1752f8afbe8ce92040c9650a2313`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
