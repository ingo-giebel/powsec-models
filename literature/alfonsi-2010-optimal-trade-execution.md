---
title: "Optimal Trade Execution and Absence of Price Manipulations in Limit Order Book Models"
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
reference_key: "alfonsi-2010-optimal-trade-execution"
---
# Optimal Trade Execution and Absence of Price Manipulations in Limit Order Book Models

This record registers and evaluates *Optimal Trade Execution and Absence of Price Manipulations in Limit Order Book Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alfonsi, A., & Schied, A. (2010). *Optimal Trade Execution and Absence of Price Manipulations in Limit Order Book Models*. SIAM Journal on Financial Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/090762786).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alfonsi-2010-optimal-trade-execution",
  "type": "article-journal",
  "title": "Optimal Trade Execution and Absence of Price Manipulations in Limit Order Book Models",
  "author": [
    {
      "given": "Aur\u00e9lien",
      "family": "Alfonsi"
    },
    {
      "given": "Alexander",
      "family": "Schied"
    }
  ],
  "container-title": "SIAM Journal on Financial Mathematics",
  "issued": {
    "date-parts": [
      [
        2010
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
  "URL": "https://doi.org/10.1137/090762786",
  "DOI": "10.1137/090762786"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/090762786`, OpenAlex `W2570733371`). Inspected abstract and bibliographic scope (880 characters of registry abstract text; `135` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5163264509a98c7aac75060a5cb9ef929d68bd90e86e2e6e7e152a8e83ff2060`) are staged outside version control under gitignored `literature/downloads/metadata/alfonsi-2010-optimal-trade-execution.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
