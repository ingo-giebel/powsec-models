---
title: "Dynamic Transaction Storage Strategies for a Sustainable Blockchain"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zhao-2021-dynamic-transaction-storage"
---
# Dynamic Transaction Storage Strategies for a Sustainable Blockchain

This record registers and evaluates *Dynamic Transaction Storage Strategies for a Sustainable Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhao, X., & Si, Y. (2021). *Dynamic Transaction Storage Strategies for a Sustainable Blockchain*. IEEE International Conference on Services Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/scc53864.2021.00044).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhao-2021-dynamic-transaction-storage",
  "type": "paper-conference",
  "title": "Dynamic Transaction Storage Strategies for a Sustainable Blockchain",
  "author": [
    {
      "given": "Xiongfei",
      "family": "Zhao"
    },
    {
      "given": "Yain\u2010Whar",
      "family": "Si"
    }
  ],
  "container-title": "IEEE International Conference on Services Computing",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1109/scc53864.2021.00044",
  "DOI": "10.1109/scc53864.2021.00044"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/scc53864.2021.00044`, arXiv `2202.09510`, OpenAlex `W3212576939`). Inspected abstract and bibliographic scope (932 characters of registry abstract text; `9` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2668856` bytes, SHA-256 `02607f6e821f4d8f207f32ad1fbbe1152f3bc0b0955607e99eadd753cfd362fb`) and full registry metadata snapshot (SHA-256 `c439b5ac0ac6bd5a0fb897ae7536cdf2a3258d69c4e97ccf04b559c9842abf2e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
