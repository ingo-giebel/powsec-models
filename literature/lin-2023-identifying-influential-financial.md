---
title: "Identifying influential financial stocks using simulation with a two-layer network"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lin-2023-identifying-influential-financial"
---
# Identifying influential financial stocks using simulation with a two-layer network

This record registers and evaluates *Identifying influential financial stocks using simulation with a two-layer network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lin, S., & Zhang, H. (2023). *Identifying influential financial stocks using simulation with a two-layer network*. Heliyon. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.heliyon.2023.e15161).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lin-2023-identifying-influential-financial",
  "type": "article-journal",
  "title": "Identifying influential financial stocks using simulation with a two-layer network",
  "author": [
    {
      "given": "Shiqiang",
      "family": "Lin"
    },
    {
      "given": "Hairui",
      "family": "Zhang"
    }
  ],
  "container-title": "Heliyon",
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
  "URL": "https://doi.org/10.1016/j.heliyon.2023.e15161",
  "DOI": "10.1016/j.heliyon.2023.e15161"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.heliyon.2023.e15161`, OpenAlex `W4362584690`). Inspected abstract and bibliographic scope (1033 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `06a1f2f48c9432940df53a597619c560bdb68623843e9ade988a619ad62d7df0`) are staged outside version control under gitignored `literature/downloads/metadata/lin-2023-identifying-influential-financial.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
