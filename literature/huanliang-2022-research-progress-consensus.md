---
title: "Research on Progress of Blockchain Consensus Algorithm: A Review on Recent Progress of Blockchain Consensus Algorithms"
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
reference_key: "huanliang-2022-research-progress-consensus"
---
# Research on Progress of Blockchain Consensus Algorithm: A Review on Recent Progress of Blockchain Consensus Algorithms

This record registers and evaluates *Research on Progress of Blockchain Consensus Algorithm: A Review on Recent Progress of Blockchain Consensus Algorithms* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xiong, H., Chen, M., Wu, C., Zhao, Y., & Yi, W. (2022). *Research on Progress of Blockchain Consensus Algorithm: A Review on Recent Progress of Blockchain Consensus Algorithms*. Future Internet. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/fi14020047).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huanliang-2022-research-progress-consensus",
  "type": "article-journal",
  "title": "Research on Progress of Blockchain Consensus Algorithm: A Review on Recent Progress of Blockchain Consensus Algorithms",
  "author": [
    {
      "given": "Huanliang",
      "family": "Xiong"
    },
    {
      "given": "Muxi",
      "family": "Chen"
    },
    {
      "given": "Canghai",
      "family": "Wu"
    },
    {
      "given": "Yingding",
      "family": "Zhao"
    },
    {
      "given": "Wenlong",
      "family": "Yi"
    }
  ],
  "container-title": "Future Internet",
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
  "URL": "https://doi.org/10.3390/fi14020047",
  "DOI": "10.3390/fi14020047"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/fi14020047`, OpenAlex `W4224933368`). Inspected abstract and bibliographic scope (1155 characters of registry abstract text; `152` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `84c7b42b0d1301d91d11591cc3be79f7777d471ee917c75186ea8405b3518d93`) are staged outside version control under gitignored `literature/downloads/metadata/huanliang-2022-research-progress-consensus.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
