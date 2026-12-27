---
title: "Self-exciting price impact via negative resilience in stochastic order books"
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
reference_key: "ackermann-2022-self-exciting-price"
---
# Self-exciting price impact via negative resilience in stochastic order books

This record registers and evaluates *Self-exciting price impact via negative resilience in stochastic order books* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ackermann, J., Kruse, T., & Urusov, M. A. (2022). *Self-exciting price impact via negative resilience in stochastic order books*. Annals of Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s10479-022-04973-0).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ackermann-2022-self-exciting-price",
  "type": "article-journal",
  "title": "Self-exciting price impact via negative resilience in stochastic order books",
  "author": [
    {
      "given": "Julia",
      "family": "Ackermann"
    },
    {
      "given": "Thomas",
      "family": "Kruse"
    },
    {
      "given": "Mikhail Aleksandrovich",
      "family": "Urusov"
    }
  ],
  "container-title": "Annals of Operations Research",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1007/s10479-022-04973-0",
  "DOI": "10.1007/s10479-022-04973-0"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s10479-022-04973-0`, arXiv `2112.03789`, OpenAlex `W4297422538`). Inspected abstract and bibliographic scope (588 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `936313` bytes, SHA-256 `f5bd802567e627f1cc9361e3bb64b221443402380d85e9115a3c0c4093efccc4`) and full registry metadata snapshot (SHA-256 `439b4ddda0ab9ed39dbd48c35240a5123c26d2e9d848b0f646f5152e54d16b68`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
