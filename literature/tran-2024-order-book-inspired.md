---
title: "Order Book Inspired Automated Market Making"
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
reference_key: "tran-2024-order-book-inspired"
---
# Order Book Inspired Automated Market Making

This record registers and evaluates *Order Book Inspired Automated Market Making* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tran, T., Tran, D. A., & Nguyen, T. (2024). *Order Book Inspired Automated Market Making*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2024.3372402).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tran-2024-order-book-inspired",
  "type": "article-journal",
  "title": "Order Book Inspired Automated Market Making",
  "author": [
    {
      "given": "Tuan",
      "family": "Tran"
    },
    {
      "given": "Duc A.",
      "family": "Tran"
    },
    {
      "given": "Tam",
      "family": "Nguyen"
    }
  ],
  "container-title": "IEEE Access",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1109/access.2024.3372402",
  "DOI": "10.1109/access.2024.3372402"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2024.3372402`, OpenAlex `W4392399532`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5518407` bytes, SHA-256 `2be0ce90d5b89f28b8eb1202814eeb57ca32fb8bc336ce42864713bce262a23a`) and full registry metadata snapshot (SHA-256 `c7f6e66974eff29be9594ab0c909bcb4390e3f2bee358abf7dcdeb9aa27cc914`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
