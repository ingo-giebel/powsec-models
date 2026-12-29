---
title: "The Gap Game"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "tsabary-2018-gap-game"
---
# The Gap Game

This record registers and evaluates *The Gap Game* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tsabary, I., & Eyal, I. (2018). *The Gap Game*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3243734.3243737).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tsabary-2018-gap-game",
  "type": "paper-conference",
  "title": "The Gap Game",
  "author": [
    {
      "given": "Itay",
      "family": "Tsabary"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1145/3243734.3243737",
  "DOI": "10.1145/3243734.3243737"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3243734.3243737`, arXiv `1805.05288`, OpenAlex `W2890849264`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `113` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `603435` bytes, SHA-256 `368641aa9a7f094a1824ae4f47a1f159e876f02ac5e37306b3dd09d9d3f68831`) and full registry metadata snapshot (SHA-256 `b8da76074e87fb1b2b298f9f08cf4cf85f5ab96ac033d983a7a1ccf6fefdfd10`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Tsabary & Eyal CCS'18 Gap Game showing decentralized mining centralization pressures without block rewards. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
