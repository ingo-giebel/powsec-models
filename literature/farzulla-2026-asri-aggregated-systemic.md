---
title: "ASRI: An Aggregated Systemic Risk Index for Cryptocurrency Markets"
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
reference_key: "farzulla-2026-asri-aggregated-systemic"
---
# ASRI: An Aggregated Systemic Risk Index for Cryptocurrency Markets

This record registers and evaluates *ASRI: An Aggregated Systemic Risk Index for Cryptocurrency Markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Farzulla, M., & Maksakov, A. (2026). *ASRI: An Aggregated Systemic Risk Index for Cryptocurrency Markets*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2602.03874).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "farzulla-2026-asri-aggregated-systemic",
  "type": "report",
  "title": "ASRI: An Aggregated Systemic Risk Index for Cryptocurrency Markets",
  "author": [
    {
      "given": "Murad",
      "family": "Farzulla"
    },
    {
      "given": "Andrew",
      "family": "Maksakov"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2602.03874",
  "DOI": "10.48550/arxiv.2602.03874"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2602.03874`, arXiv `2602.03874`, OpenAlex `W7127983476`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1102754` bytes, SHA-256 `709612d0bebb25a0d0cb34b694bbe89c76d6919d8060283b9830f842305058cb`) and full registry metadata snapshot (SHA-256 `13f7cb194869a230eae52f1c5ff1967ace734dd9b9b2606ab37a3ef3280458e5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
