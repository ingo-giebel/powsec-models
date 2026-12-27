---
title: "A core-based quota allocation model for the Bitcoin-refunded Blockchain network"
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
reference_key: "bolonhez-2022-core-quota-allocation"
---
# A core-based quota allocation model for the Bitcoin-refunded Blockchain network

This record registers and evaluates *A core-based quota allocation model for the Bitcoin-refunded Blockchain network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bolonhez, E. M. B., Silva, T., & Fanzeres, B. (2022). *A core-based quota allocation model for the Bitcoin-refunded Blockchain network*. Expert Systems with Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.eswa.2022.118201).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bolonhez-2022-core-quota-allocation",
  "type": "article-journal",
  "title": "A core-based quota allocation model for the Bitcoin-refunded Blockchain network",
  "author": [
    {
      "given": "Eduardo Mauro Baptista",
      "family": "Bolonhez"
    },
    {
      "given": "Thuener",
      "family": "Silva"
    },
    {
      "given": "Bruno",
      "family": "Fanzeres"
    }
  ],
  "container-title": "Expert Systems with Applications",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.eswa.2022.118201",
  "DOI": "10.1016/j.eswa.2022.118201"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.eswa.2022.118201`, OpenAlex `W4286255603`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `559305` bytes, SHA-256 `1305cb00e6a2baa1ffd86b9ae4c0cacb4afc5605e0806b55d95abe33016054e7`) and full registry metadata snapshot (SHA-256 `3b010f0d60cad11a219fea67993acad073f92f61c4d5554d1b042a4396b196ef`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
