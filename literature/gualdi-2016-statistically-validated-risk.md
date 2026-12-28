---
title: "Statistically validated network of portfolio overlaps and systemic risk"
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
reference_key: "gualdi-2016-statistically-validated-risk"
---
# Statistically validated network of portfolio overlaps and systemic risk

This record registers and evaluates *Statistically validated network of portfolio overlaps and systemic risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gualdi, S., Cimini, G., Primicerio, K., Di Clemente, R., & Challet, D. (2016). *Statistically validated network of portfolio overlaps and systemic risk*. Scientific Reports. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1038/srep39467).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gualdi-2016-statistically-validated-risk",
  "type": "article-journal",
  "title": "Statistically validated network of portfolio overlaps and systemic risk",
  "author": [
    {
      "given": "Stanislao",
      "family": "Gualdi"
    },
    {
      "given": "Giulio",
      "family": "Cimini"
    },
    {
      "given": "Kevin",
      "family": "Primicerio"
    },
    {
      "given": "Riccardo",
      "family": "Di Clemente"
    },
    {
      "given": "Damien",
      "family": "Challet"
    }
  ],
  "container-title": "Scientific Reports",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1038/srep39467",
  "DOI": "10.1038/srep39467"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1038/srep39467`, arXiv `1603.05914`, OpenAlex `W2527974714`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `119` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `6660721` bytes, SHA-256 `f0a4126873e4906d0854bc44822748c43f696abae04746a75f88fe5addc43fcd`) and full registry metadata snapshot (SHA-256 `f90c6c85a11c5377f6262ff1ad0824138b901cd626d989266dc82f860a84d0f4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
