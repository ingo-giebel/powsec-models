---
title: "A Study on the Relationship between Limit Order Book Depth and Price Impact in the U.S. Stock Market"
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
reference_key: "diao-2026-study-relationship-limit"
---
# A Study on the Relationship between Limit Order Book Depth and Price Impact in the U.S. Stock Market

This record registers and evaluates *A Study on the Relationship between Limit Order Book Depth and Price Impact in the U.S. Stock Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Diao, S. (2026). *A Study on the Relationship between Limit Order Book Depth and Price Impact in the U.S. Stock Market*. Financial Engineering and Risk Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.23977/ferm.2026.090117).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "diao-2026-study-relationship-limit",
  "type": "article-journal",
  "title": "A Study on the Relationship between Limit Order Book Depth and Price Impact in the U.S. Stock Market",
  "author": [
    {
      "given": "Sitong",
      "family": "Diao"
    }
  ],
  "container-title": "Financial Engineering and Risk Management",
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
  "URL": "https://doi.org/10.23977/ferm.2026.090117",
  "DOI": "10.23977/ferm.2026.090117"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.23977/ferm.2026.090117`, OpenAlex `W7240534177`). Inspected abstract and bibliographic scope (937 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1669609` bytes, SHA-256 `2439efca491915a605c6c303399addaa2f06c39a23863a729f5a6ca6a319c3b1`) and full registry metadata snapshot (SHA-256 `2e3e5c218b44e1d9494ae174fc7597c457ce0a8efb94fc92f983c662d42b63f8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
