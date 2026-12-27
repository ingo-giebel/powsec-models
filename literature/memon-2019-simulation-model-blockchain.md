---
title: "Simulation Model for Blockchain Systems Using Queuing Theory"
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
reference_key: "memon-2019-simulation-model-blockchain"
---
# Simulation Model for Blockchain Systems Using Queuing Theory

This record registers and evaluates *Simulation Model for Blockchain Systems Using Queuing Theory* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Memon, R. A., Li, J., & Ahmed, J. (2019). *Simulation Model for Blockchain Systems Using Queuing Theory*. Electronics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/electronics8020234).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "memon-2019-simulation-model-blockchain",
  "type": "article-journal",
  "title": "Simulation Model for Blockchain Systems Using Queuing Theory",
  "author": [
    {
      "given": "Raheel Ahmed",
      "family": "Memon"
    },
    {
      "given": "Jianping",
      "family": "Li"
    },
    {
      "given": "Junaid",
      "family": "Ahmed"
    }
  ],
  "container-title": "Electronics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3390/electronics8020234",
  "DOI": "10.3390/electronics8020234"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/electronics8020234`, OpenAlex `W2915469157`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `134` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bb67888cd2133a3da4c04b8a1eba1f0d06fa06119a4ac6bd54a02caff87a6843`) are staged outside version control under gitignored `literature/downloads/metadata/memon-2019-simulation-model-blockchain.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
