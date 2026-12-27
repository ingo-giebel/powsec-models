---
title: "Government bond-backed repo markets: between resilience and vulnerability"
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
reference_key: "banegas-2026-government-bond-backed"
---
# Government bond-backed repo markets: between resilience and vulnerability

This record registers and evaluates *Government bond-backed repo markets: between resilience and vulnerability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Banegas, A., Devigne, L., Mamburu, M., Nikolaou, K., Samarina, A., & Tamburrini, F. (2026). *Government bond-backed repo markets: between resilience and vulnerability*. Finance and Economics Discussion Series. Retrieved December 7, 2026, from [primary source](https://doi.org/10.17016/feds.2026.057).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "banegas-2026-government-bond-backed",
  "type": "article-journal",
  "title": "Government bond-backed repo markets: between resilience and vulnerability",
  "author": [
    {
      "given": "Ayelen",
      "family": "Banegas"
    },
    {
      "given": "Lucas",
      "family": "Devigne"
    },
    {
      "given": "Mulalo",
      "family": "Mamburu"
    },
    {
      "given": "Kleopatra",
      "family": "Nikolaou"
    },
    {
      "given": "Anna",
      "family": "Samarina"
    },
    {
      "given": "Fabio",
      "family": "Tamburrini"
    }
  ],
  "container-title": "Finance and Economics Discussion Series",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.17016/feds.2026.057",
  "DOI": "10.17016/feds.2026.057"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.17016/feds.2026.057`, OpenAlex `W7204443290`). Inspected abstract and bibliographic scope (1138 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `447224` bytes, SHA-256 `c5d54e2cec5580d7227d89e3c6e4e2589252148e5998ebffcad01373479dd72e`) and full registry metadata snapshot (SHA-256 `83af8b1679f54becb3e0f18cc148381402ea917d61cd21190b8cfffa6e189026`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
