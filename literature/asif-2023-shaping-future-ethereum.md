---
title: "Shaping the future of Ethereum: exploring energy consumption in Proof-of-Work and Proof-of-Stake consensus"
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
reference_key: "asif-2023-shaping-future-ethereum"
---
# Shaping the future of Ethereum: exploring energy consumption in Proof-of-Work and Proof-of-Stake consensus

This record registers and evaluates *Shaping the future of Ethereum: exploring energy consumption in Proof-of-Work and Proof-of-Stake consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Asif, R., & Hassan, S. R. (2023). *Shaping the future of Ethereum: exploring energy consumption in Proof-of-Work and Proof-of-Stake consensus*. Frontiers in Blockchain. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fbloc.2023.1151724).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "asif-2023-shaping-future-ethereum",
  "type": "article-journal",
  "title": "Shaping the future of Ethereum: exploring energy consumption in Proof-of-Work and Proof-of-Stake consensus",
  "author": [
    {
      "given": "Rameez",
      "family": "Asif"
    },
    {
      "given": "Syed Raheel",
      "family": "Hassan"
    }
  ],
  "container-title": "Frontiers in Blockchain",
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
  "URL": "https://doi.org/10.3389/fbloc.2023.1151724",
  "DOI": "10.3389/fbloc.2023.1151724"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fbloc.2023.1151724`, OpenAlex `W4386328428`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `123` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a317f2702fe6da9a03f49d627282176220f583fffa75c4f47f0bf954e1a006d1`) are staged outside version control under gitignored `literature/downloads/metadata/asif-2023-shaping-future-ethereum.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
