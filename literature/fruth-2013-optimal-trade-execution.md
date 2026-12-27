---
title: "OPTIMAL TRADE EXECUTION AND PRICE MANIPULATION IN ORDER BOOKS WITH TIME‐VARYING LIQUIDITY"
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
reference_key: "fruth-2013-optimal-trade-execution"
---
# OPTIMAL TRADE EXECUTION AND PRICE MANIPULATION IN ORDER BOOKS WITH TIME‐VARYING LIQUIDITY

This record registers and evaluates *OPTIMAL TRADE EXECUTION AND PRICE MANIPULATION IN ORDER BOOKS WITH TIME‐VARYING LIQUIDITY* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fruth, A., Schoeneborn, T., & Urusov, M. A. (2013). *OPTIMAL TRADE EXECUTION AND PRICE MANIPULATION IN ORDER BOOKS WITH TIME‐VARYING LIQUIDITY*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/mafi.12022).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fruth-2013-optimal-trade-execution",
  "type": "article-journal",
  "title": "OPTIMAL TRADE EXECUTION AND PRICE MANIPULATION IN ORDER BOOKS WITH TIME\u2010VARYING LIQUIDITY",
  "author": [
    {
      "given": "Antje",
      "family": "Fruth"
    },
    {
      "given": "Torsten",
      "family": "Schoeneborn"
    },
    {
      "given": "Mikhail Aleksandrovich",
      "family": "Urusov"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1111/mafi.12022",
  "DOI": "10.1111/mafi.12022"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/mafi.12022`, arXiv `1109.2631`, OpenAlex `W2950331240`). Inspected abstract and bibliographic scope (922 characters of registry abstract text; `79` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `504481` bytes, SHA-256 `0cfa191e472d4e5484f8ad27316760ff41cf9fb5d425d352f4ab32bad011fd0b`) and full registry metadata snapshot (SHA-256 `a551de89a2d220d2f91f23e8f7647c4ac6979adc744d24002889dbe5bd367943`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
