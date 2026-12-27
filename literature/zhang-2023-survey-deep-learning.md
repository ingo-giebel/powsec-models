---
title: "A survey of deep learning applications in cryptocurrency"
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
reference_key: "zhang-2023-survey-deep-learning"
---
# A survey of deep learning applications in cryptocurrency

This record registers and evaluates *A survey of deep learning applications in cryptocurrency* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, J., Cai, K., & Wen, J. (2023). *A survey of deep learning applications in cryptocurrency*. iScience. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.isci.2023.108509).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2023-survey-deep-learning",
  "type": "article-journal",
  "title": "A survey of deep learning applications in cryptocurrency",
  "author": [
    {
      "given": "Junhuan",
      "family": "Zhang"
    },
    {
      "given": "Kewei",
      "family": "Cai"
    },
    {
      "given": "Jiaqi",
      "family": "Wen"
    }
  ],
  "container-title": "iScience",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.isci.2023.108509",
  "DOI": "10.1016/j.isci.2023.108509"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.isci.2023.108509`, OpenAlex `W4388915157`). Inspected abstract and bibliographic scope (1141 characters of registry abstract text; `87` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2ac614479d9d60aad3b7d7024460b2028403e212260e84df9c9a72ed0469cfe9`) are staged outside version control under gitignored `literature/downloads/metadata/zhang-2023-survey-deep-learning.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
