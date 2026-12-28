---
title: "Optimal Execution under Liquidity Uncertainty"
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
reference_key: "chevalier-2026-optimal-execution-liquidity"
---
# Optimal Execution under Liquidity Uncertainty

This record registers and evaluates *Optimal Execution under Liquidity Uncertainty* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chevalier, E., Hafsi, Y., Ly Vath, V., & Pulido, S. (2026). *Optimal Execution under Liquidity Uncertainty*. SIAM Journal on Financial Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/25m1772952).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chevalier-2026-optimal-execution-liquidity",
  "type": "article-journal",
  "title": "Optimal Execution under Liquidity Uncertainty",
  "author": [
    {
      "given": "Etienne",
      "family": "Chevalier"
    },
    {
      "given": "Yadh",
      "family": "Hafsi"
    },
    {
      "given": "Vathana",
      "family": "Ly Vath"
    },
    {
      "given": "Sergio",
      "family": "Pulido"
    }
  ],
  "container-title": "SIAM Journal on Financial Mathematics",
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
  "URL": "https://doi.org/10.1137/25m1772952",
  "DOI": "10.1137/25m1772952"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/25m1772952`, arXiv `2506.11813`, OpenAlex `W4414565288`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `958738` bytes, SHA-256 `9de29f27c5846b80e4b7d887046caa57f6d08b38bd36014f95cd3213b94edbae`) and full registry metadata snapshot (SHA-256 `7ec2ee676eeea5eee95dc42d41242698d5a203dfdd2d1eb13931af6b9b889631`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
