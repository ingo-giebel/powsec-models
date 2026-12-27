---
title: "Delegated Proof of Stake With Downgrade: A Secure and Efficient Blockchain Consensus Algorithm With Downgrade Mechanism"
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
reference_key: "yang-2019-delegated-proof-stake"
---
# Delegated Proof of Stake With Downgrade: A Secure and Efficient Blockchain Consensus Algorithm With Downgrade Mechanism

This record registers and evaluates *Delegated Proof of Stake With Downgrade: A Secure and Efficient Blockchain Consensus Algorithm With Downgrade Mechanism* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yang, F., Zhou, W. M., Wu, Q., Long, R., Xiong, N. N., & Zhou, M. (2019). *Delegated Proof of Stake With Downgrade: A Secure and Efficient Blockchain Consensus Algorithm With Downgrade Mechanism*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2019.2935149).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yang-2019-delegated-proof-stake",
  "type": "article-journal",
  "title": "Delegated Proof of Stake With Downgrade: A Secure and Efficient Blockchain Consensus Algorithm With Downgrade Mechanism",
  "author": [
    {
      "given": "Fan",
      "family": "Yang"
    },
    {
      "given": "Wei Min",
      "family": "Zhou"
    },
    {
      "given": "Qingqing",
      "family": "Wu"
    },
    {
      "given": "Rui",
      "family": "Long"
    },
    {
      "given": "Naixue N.",
      "family": "Xiong"
    },
    {
      "given": "Meiqi",
      "family": "Zhou"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2019.2935149",
  "DOI": "10.1109/access.2019.2935149"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2019.2935149`, OpenAlex `W2967604605`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `402` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `10093378` bytes, SHA-256 `bc51691858286fe3a7206c01a9e29e07ddcaf26d27b5615b11edb3ecf8384e61`) and full registry metadata snapshot (SHA-256 `92d6f2d09e821c8d0fa84a776cbeeab2e4a0360adbd4bc9434adb17664f73935`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
