---
title: "Pooling Liquidity Pools in AMMs"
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
reference_key: "bagnulo-2025-pooling-liquidity-pools"
---
# Pooling Liquidity Pools in AMMs

This record registers and evaluates *Pooling Liquidity Pools in AMMs* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bagnulo, M., Hernando-Veciana, Á., & Smyrniotis, E. (2025). *Pooling Liquidity Pools in AMMs*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2503.09765).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bagnulo-2025-pooling-liquidity-pools",
  "type": "report",
  "title": "Pooling Liquidity Pools in AMMs",
  "author": [
    {
      "given": "Marcelo",
      "family": "Bagnulo"
    },
    {
      "given": "\u00c1ngel",
      "family": "Hernando-Veciana"
    },
    {
      "given": "Efthymios",
      "family": "Smyrniotis"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.48550/arxiv.2503.09765",
  "DOI": "10.48550/arxiv.2503.09765"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2503.09765`, arXiv `2503.09765`, OpenAlex `W4416032573`). Inspected abstract and bibliographic scope (809 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1928815` bytes, SHA-256 `7455d6b36b39b89c261fb7273ebe91aa258c3f728ba9480ea9e93bc580825ffd`) and full registry metadata snapshot (SHA-256 `c39994a09e42787afbe38e7665791233d671b4f19d77d1dd8cdbdfc01861d032`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
