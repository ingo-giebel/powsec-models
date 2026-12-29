---
title: "An Axiomatic Approach to Block Rewards"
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
reference_key: "chen-2019-axiomatic-approach-block"
---
# An Axiomatic Approach to Block Rewards

This record registers and evaluates *An Axiomatic Approach to Block Rewards* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, X., Papadimitriou, C. H., & Roughgarden, T. (2019). *An Axiomatic Approach to Block Rewards*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3318041.3355470).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2019-axiomatic-approach-block",
  "type": "paper-conference",
  "title": "An Axiomatic Approach to Block Rewards",
  "author": [
    {
      "given": "Xi",
      "family": "Chen"
    },
    {
      "given": "Christos H.",
      "family": "Papadimitriou"
    },
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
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
  "URL": "https://doi.org/10.1145/3318041.3355470",
  "DOI": "10.1145/3318041.3355470"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3318041.3355470`, arXiv `1909.10645`, OpenAlex `W2982187894`). Inspected abstract and bibliographic scope (1045 characters of registry abstract text; `72` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d8c96bab95156ab56da570688d2dfdb73f4f36e33d818a390353169d32b4957d`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2019-axiomatic-approach-block.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Chen-Papadimitriou-Roughgarden AFT'19 axiomatic reward allocation in PoW. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
