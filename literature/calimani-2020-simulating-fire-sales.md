---
title: "Simulating Fire Sales in a System of Banks and Asset Managers"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "calimani-2020-simulating-fire-sales"
---
# Simulating Fire Sales in a System of Banks and Asset Managers

This record registers and evaluates *Simulating Fire Sales in a System of Banks and Asset Managers* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Calimani, S., Hałaj, G., & Żochowski, D. (2020). *Simulating Fire Sales in a System of Banks and Asset Managers* (ECB Working Paper Series No. 2373). European Central Bank. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2866/191320).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "calimani-2020-simulating-fire-sales",
  "type": "report",
  "title": "Simulating Fire Sales in a System of Banks and Asset Managers",
  "author": [
    {
      "given": "Susanna",
      "family": "Calimani"
    },
    {
      "given": "Grzegorz",
      "family": "Hałaj"
    },
    {
      "given": "Dawid",
      "family": "Żochowski"
    }
  ],
  "collection-title": "ECB Working Paper Series",
  "number": "2373",
  "publisher": "European Central Bank",
  "genre": "Working paper",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.2866/191320",
  "DOI": "10.2866/191320"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2866/191320`, OpenAlex `W3176433401`). Inspected abstract and bibliographic scope (985 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1258898` bytes, SHA-256 `c7cb40426f74a07ddd5683e36f5cbb2bc97a2668d291c2251cf4b2213485367e`) and full registry metadata snapshot (SHA-256 `c3e643f090a8dd16664eba1bfab2323d0a3832a8ffc61317eb67cd797e88462c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
