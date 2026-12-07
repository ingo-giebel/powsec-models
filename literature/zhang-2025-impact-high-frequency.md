---
title: "The Impact of High-Frequency Trading on Market Liquidity: A Mathematical Approach"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zhang-2025-impact-high-frequency"
---
# The Impact of High-Frequency Trading on Market Liquidity: A Mathematical Approach

This record registers and evaluates *The Impact of High-Frequency Trading on Market Liquidity: A Mathematical Approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, C. (2025). *The Impact of High-Frequency Trading on Market Liquidity: A Mathematical Approach*. Advances in Economics Management and Political Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.54254/2754-1169/2025.bj24020).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2025-impact-high-frequency",
  "type": "article-journal",
  "title": "The Impact of High-Frequency Trading on Market Liquidity: A Mathematical Approach",
  "author": [
    {
      "given": "Chunran",
      "family": "Zhang"
    }
  ],
  "container-title": "Advances in Economics Management and Political Sciences",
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
  "URL": "https://doi.org/10.54254/2754-1169/2025.bj24020",
  "DOI": "10.54254/2754-1169/2025.bj24020"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.54254/2754-1169/2025.bj24020`, OpenAlex `W4411354760`). Inspected abstract and bibliographic scope (1124 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7fa5c888e4a4c4827862a1496f38e4860ab490d803a175354563ace23b54edf7`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2025-impact-high-frequency.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
