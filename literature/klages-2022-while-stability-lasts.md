---
title: "While stability lasts: A stochastic model of noncustodial stablecoins"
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
reference_key: "klages-2022-while-stability-lasts"
---
# While stability lasts: A stochastic model of noncustodial stablecoins

This record registers and evaluates *While stability lasts: A stochastic model of noncustodial stablecoins* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Klages‐Mundt, A., & Minca, A. (2022). *While stability lasts: A stochastic model of noncustodial stablecoins*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/mafi.12357).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "klages-2022-while-stability-lasts",
  "type": "article-journal",
  "title": "While stability lasts: A stochastic model of noncustodial stablecoins",
  "author": [
    {
      "given": "Ariah",
      "family": "Klages\u2010Mundt"
    },
    {
      "given": "Andreea",
      "family": "Minca"
    }
  ],
  "container-title": "Mathematical Finance",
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
  "URL": "https://doi.org/10.1111/mafi.12357",
  "DOI": "10.1111/mafi.12357"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/mafi.12357`, arXiv `2004.01304`, OpenAlex `W4286698121`). Inspected abstract and bibliographic scope (1145 characters of registry abstract text; `63` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `924912` bytes, SHA-256 `7d55b1cf6c508de867b34e48da1f1f6f1e1f2335d2f07d6d4352939a0aae48ae`) and full registry metadata snapshot (SHA-256 `a3537e0623e47802eaa11accc058d7f24a8c5910a7a3e38f46e5d2ce622d8670`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
