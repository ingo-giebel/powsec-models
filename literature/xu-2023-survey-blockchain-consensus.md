---
title: "A Survey of Blockchain Consensus Protocols"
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
reference_key: "xu-2023-survey-blockchain-consensus"
---
# A Survey of Blockchain Consensus Protocols

This record registers and evaluates *A Survey of Blockchain Consensus Protocols* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xu, J., Wang, C., & Jia, X. (2023). *A Survey of Blockchain Consensus Protocols*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3579845).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "xu-2023-survey-blockchain-consensus",
  "type": "article-journal",
  "title": "A Survey of Blockchain Consensus Protocols",
  "author": [
    {
      "given": "Jie",
      "family": "Xu"
    },
    {
      "given": "Cong",
      "family": "Wang"
    },
    {
      "given": "Xiaohua",
      "family": "Jia"
    }
  ],
  "container-title": "ACM Computing Surveys",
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
  "URL": "https://doi.org/10.1145/3579845",
  "DOI": "10.1145/3579845"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3579845`, OpenAlex `W4315647104`). Inspected abstract and bibliographic scope (772 characters of registry abstract text; `356` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a49ce0bfa5749c836f2d6039951dc7517cad59d5c2903aa138e47ad1e799efe9`) are staged outside version control under gitignored `literature/downloads/metadata/xu-2023-survey-blockchain-consensus.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
