---
title: "Decentralised finance and automated market making: Execution and speculation"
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
reference_key: "cartea-2025-decentralised-finance-market"
---
# Decentralised finance and automated market making: Execution and speculation

This record registers and evaluates *Decentralised finance and automated market making: Execution and speculation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cartea, Á., Drissi, F., & Monga, M. (2025). *Decentralised finance and automated market making: Execution and speculation*. Journal of Economic Dynamics and Control. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jedc.2025.105134).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cartea-2025-decentralised-finance-market",
  "type": "article-journal",
  "title": "Decentralised finance and automated market making: Execution and speculation",
  "author": [
    {
      "given": "\u00c1lvaro",
      "family": "Cartea"
    },
    {
      "given": "Fay\u00e7al",
      "family": "Drissi"
    },
    {
      "given": "Marcello",
      "family": "Monga"
    }
  ],
  "container-title": "Journal of Economic Dynamics and Control",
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
  "URL": "https://doi.org/10.1016/j.jedc.2025.105134",
  "DOI": "10.1016/j.jedc.2025.105134"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jedc.2025.105134`, arXiv `2307.03499`, OpenAlex `W4411540063`). Inspected abstract and bibliographic scope (860 characters of registry abstract text; `62` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c4b0107864191f08ad8df336a2391834453e837a18525e3b2cc84869a02a870d`) are staged outside version control under gitignored `literature/downloads/metadata/cartea-2025-decentralised-finance-market.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
