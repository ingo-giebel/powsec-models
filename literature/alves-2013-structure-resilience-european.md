---
title: "The Structure and Resilience of the European Interbank Market"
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
reference_key: "alves-2013-structure-resilience-european"
---
# The Structure and Resilience of the European Interbank Market

This record registers and evaluates *The Structure and Resilience of the European Interbank Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alves, I. B., Ferrari, S., Franchini, P., Héam, J.-C., Jurča, P., Laviola, S., Langfield, S., Liedorp, F. R., Sánchez, A., Tavolaro, S., & Vuillemey, G. (2013). *The Structure and Resilience of the European Interbank Market*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3723333).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alves-2013-structure-resilience-european",
  "type": "report",
  "title": "The Structure and Resilience of the European Interbank Market",
  "author": [
    {
      "given": "Ivan B.",
      "family": "Alves"
    },
    {
      "given": "Stijn",
      "family": "Ferrari"
    },
    {
      "given": "Pietro",
      "family": "Franchini"
    },
    {
      "given": "Jean-Cyprien",
      "family": "H\u00e9am"
    },
    {
      "given": "Pavol",
      "family": "Jur\u010da"
    },
    {
      "given": "Sebastiano",
      "family": "Laviola"
    },
    {
      "given": "Sam",
      "family": "Langfield"
    },
    {
      "given": "Franka R.",
      "family": "Liedorp"
    },
    {
      "given": "Antonio",
      "family": "S\u00e1nchez"
    },
    {
      "given": "Santiago",
      "family": "Tavolaro"
    },
    {
      "given": "Guillaume",
      "family": "Vuillemey"
    }
  ],
  "publisher": "SSRN",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.2139/ssrn.3723333",
  "DOI": "10.2139/ssrn.3723333"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3723333`, OpenAlex `W2612129585`). Inspected registry bibliographic record, venue classification, and citation metadata (`77` recorded citations at verification). A verified local artifact (`application/pdf`, `2320447` bytes, SHA-256 `b24d09ff95126d5afdfe9041e0b05c16c5006c5639c1993693260341e2e8a44f`) and full registry metadata snapshot (SHA-256 `9327b40a004d67ea40805cfe7cbed01144945c037bc22985817a68e862457429`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
