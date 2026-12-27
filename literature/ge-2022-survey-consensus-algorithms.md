---
title: "Survey of Consensus Algorithms for Proof of Stake in Blockchain"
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
reference_key: "ge-2022-survey-consensus-algorithms"
---
# Survey of Consensus Algorithms for Proof of Stake in Blockchain

This record registers and evaluates *Survey of Consensus Algorithms for Proof of Stake in Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ge, L., Wang, J., & Zhang, G. (2022). *Survey of Consensus Algorithms for Proof of Stake in Blockchain*. Security and Communication Networks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2022/2812526).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ge-2022-survey-consensus-algorithms",
  "type": "article-journal",
  "title": "Survey of Consensus Algorithms for Proof of Stake in Blockchain",
  "author": [
    {
      "given": "Lina",
      "family": "Ge"
    },
    {
      "given": "Jie",
      "family": "Wang"
    },
    {
      "given": "Guifen",
      "family": "Zhang"
    }
  ],
  "container-title": "Security and Communication Networks",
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
  "URL": "https://doi.org/10.1155/2022/2812526",
  "DOI": "10.1155/2022/2812526"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2022/2812526`, OpenAlex `W4281950382`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `62` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ab3083015fd6fb97c9f6db703c8ba1b44005c1b9d3da137bbaa2987590437ef8`) are staged outside version control under gitignored `literature/downloads/metadata/ge-2022-survey-consensus-algorithms.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
