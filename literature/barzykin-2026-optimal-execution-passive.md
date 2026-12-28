---
title: "Optimal Execution with Passive Market Impact"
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
reference_key: "barzykin-2026-optimal-execution-passive"
---
# Optimal Execution with Passive Market Impact

This record registers and evaluates *Optimal Execution with Passive Market Impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barzykin, A., Boyce, R., Neuman, E., & Tuschmann, S. (2026). *Optimal Execution with Passive Market Impact*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2607.28323).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barzykin-2026-optimal-execution-passive",
  "type": "report",
  "title": "Optimal Execution with Passive Market Impact",
  "author": [
    {
      "given": "Alexander",
      "family": "Barzykin"
    },
    {
      "given": "Robert",
      "family": "Boyce"
    },
    {
      "given": "Eyal",
      "family": "Neuman"
    },
    {
      "given": "Sturmius",
      "family": "Tuschmann"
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
  "URL": "https://doi.org/10.48550/arxiv.2607.28323",
  "DOI": "10.48550/arxiv.2607.28323"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2607.28323`, arXiv `2607.28323`, OpenAlex `W7171984658`). Inspected abstract and bibliographic scope (1189 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1046703` bytes, SHA-256 `cf3867209c2d1855902607ffb500fe1052835448b10291fc9067ec01a8394bf0`) and full registry metadata snapshot (SHA-256 `d4e4858f84f4c0c26fe4279e1b840c55e434943abb248d71b647927bb6801a66`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
