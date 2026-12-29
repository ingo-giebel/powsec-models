---
title: "FruitChains: A Fair Blockchain"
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
reference_key: "pass-2017-fruitchains-fair-blockchain"
---
# FruitChains: A Fair Blockchain

This record registers and evaluates *FruitChains: A Fair Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pass, R., & Shi, E. (2017). *FruitChains: A Fair Blockchain*. ACM Symposium on Principles of Distributed Computing (PODC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3087801.3087809).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pass-2017-fruitchains-fair-blockchain",
  "type": "paper-conference",
  "title": "FruitChains: A Fair Blockchain",
  "author": [
    {
      "given": "Rafael",
      "family": "Pass"
    },
    {
      "given": "Elaine",
      "family": "Shi"
    }
  ],
  "container-title": "ACM Symposium on Principles of Distributed Computing (PODC)",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1145/3087801.3087809",
  "DOI": "10.1145/3087801.3087809"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3087801.3087809`, OpenAlex `W2738891482`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `414` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ca698727acfd0b2b4b7eda84363da01c5561a5cbceb81aec80f6e70b0ddc9be3`) are staged outside version control under gitignored `literature/downloads/metadata/pass-2017-fruitchains-fair-blockchain.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Pass & Shi PODC'17 FruitChains fair reward variance reduction benchmark. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
