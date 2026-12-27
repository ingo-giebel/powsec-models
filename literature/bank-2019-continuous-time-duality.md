---
title: "Continuous-time duality for superreplication with transient price impact"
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
reference_key: "bank-2019-continuous-time-duality"
---
# Continuous-time duality for superreplication with transient price impact

This record registers and evaluates *Continuous-time duality for superreplication with transient price impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bank, P., & Dolinsky, Y. (2019). *Continuous-time duality for superreplication with transient price impact*. The Annals of Applied Probability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1214/19-aap1498).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bank-2019-continuous-time-duality",
  "type": "article-journal",
  "title": "Continuous-time duality for superreplication with transient price impact",
  "author": [
    {
      "given": "Peter",
      "family": "Bank"
    },
    {
      "given": "Yan",
      "family": "Dolinsky"
    }
  ],
  "container-title": "The Annals of Applied Probability",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1214/19-aap1498",
  "DOI": "10.1214/19-aap1498"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1214/19-aap1498`, arXiv `1808.09807`, OpenAlex `W2999242991`). Inspected abstract and bibliographic scope (999 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `321679` bytes, SHA-256 `80b6e64f0c912b02029a1f828ca146877d4a73b6d8e6877b354596514d2bed31`) and full registry metadata snapshot (SHA-256 `ed307bc2fb07d6865ab4b580757de660b33f012523956df4b933105a6241c43f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
