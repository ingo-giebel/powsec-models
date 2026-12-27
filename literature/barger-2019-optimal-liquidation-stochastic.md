---
title: "OPTIMAL LIQUIDATION UNDER STOCHASTIC PRICE IMPACT"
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
reference_key: "barger-2019-optimal-liquidation-stochastic"
---
# OPTIMAL LIQUIDATION UNDER STOCHASTIC PRICE IMPACT

This record registers and evaluates *OPTIMAL LIQUIDATION UNDER STOCHASTIC PRICE IMPACT* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barger, W., & Lorig, M. J. (2019). *OPTIMAL LIQUIDATION UNDER STOCHASTIC PRICE IMPACT*. International Journal of Theoretical and Applied Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/s0219024918500590).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barger-2019-optimal-liquidation-stochastic",
  "type": "article-journal",
  "title": "OPTIMAL LIQUIDATION UNDER STOCHASTIC PRICE IMPACT",
  "author": [
    {
      "given": "Weston",
      "family": "Barger"
    },
    {
      "given": "Matthew J.",
      "family": "Lorig"
    }
  ],
  "container-title": "International Journal of Theoretical and Applied Finance",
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
  "URL": "https://doi.org/10.1142/s0219024918500590",
  "DOI": "10.1142/s0219024918500590"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s0219024918500590`, arXiv `1804.04170`, OpenAlex `W2798097725`). Inspected abstract and bibliographic scope (955 characters of registry abstract text; `37` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4707190` bytes, SHA-256 `1b60850645b1e2a20faf6d5931da3c648e91587cb3a35f2f5ff3cc58c9ac5f49`) and full registry metadata snapshot (SHA-256 `270ace92c5d2cada549d874b9fe907a9b1fbf369fa5b45448373c89f6fce40f2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
