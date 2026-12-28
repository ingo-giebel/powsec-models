---
title: "Optimal VWAP Execution Under Transient Price Impact"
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
reference_key: "barzykin-2019-optimal-vwap-execution"
---
# Optimal VWAP Execution Under Transient Price Impact

This record registers and evaluates *Optimal VWAP Execution Under Transient Price Impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barzykin, A., & Lillo, F. (2019). *Optimal VWAP Execution Under Transient Price Impact*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3380177).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barzykin-2019-optimal-vwap-execution",
  "type": "report",
  "title": "Optimal VWAP Execution Under Transient Price Impact",
  "author": [
    {
      "given": "Alexander",
      "family": "Barzykin"
    },
    {
      "given": "Fabrizio",
      "family": "Lillo"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.3380177",
  "DOI": "10.2139/ssrn.3380177"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3380177`, arXiv `1901.02327`, OpenAlex `W2909861430`). Inspected registry bibliographic record, venue classification, and citation metadata (`3` recorded citations at verification). A verified local artifact (`application/pdf`, `444332` bytes, SHA-256 `33ce91c5271c35afd878c95fb875ad027ce6562d0aa45df78b9f7f6464ba0bca`) and full registry metadata snapshot (SHA-256 `17390473ed1273cd34310fffa90eb9a106a410e68b2303f2100114c69232bbce`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `60/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
