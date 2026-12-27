---
title: "Liquidation Values and Debt Capacity: A Market Equilibrium Approach"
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
reference_key: "shleifer-1992-liquidation-values-debt"
---
# Liquidation Values and Debt Capacity: A Market Equilibrium Approach

This record registers and evaluates *Liquidation Values and Debt Capacity: A Market Equilibrium Approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shleifer, A., & Vishny, R. W. (1992). *Liquidation Values and Debt Capacity: A Market Equilibrium Approach*. The Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/j.1540-6261.1992.tb04661.x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shleifer-1992-liquidation-values-debt",
  "type": "article-journal",
  "title": "Liquidation Values and Debt Capacity: A Market Equilibrium Approach",
  "author": [
    {
      "given": "Andrei",
      "family": "Shleifer"
    },
    {
      "given": "Robert W.",
      "family": "Vishny"
    }
  ],
  "container-title": "The Journal of Finance",
  "issued": {
    "date-parts": [
      [
        1992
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
  "URL": "https://doi.org/10.1111/j.1540-6261.1992.tb04661.x",
  "DOI": "10.1111/j.1540-6261.1992.tb04661.x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/j.1540-6261.1992.tb04661.x`, OpenAlex `W2019222975`). Inspected abstract and bibliographic scope (589 characters of registry abstract text; `3317` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f03300a5afbc923ba7bf7359cb6531c9951adb9f0b160e8e170409322dc056fa`) are staged outside version control under gitignored `literature/downloads/metadata/shleifer-1992-liquidation-values-debt.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Shleifer & Vishny (1992) industry-equilibrium asset fire-sale discounts when specialized leveraged buyers simultaneously face binding funding constraints. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
