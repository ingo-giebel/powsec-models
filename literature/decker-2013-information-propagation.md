---
title: "Information propagation in the Bitcoin network"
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
reference_key: "decker-2013-information-propagation"
---
# Information propagation in the Bitcoin network

This record registers and evaluates *Information propagation in the Bitcoin network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Decker, C., & Wattenhofer, R. P. (2013). *Information propagation in the Bitcoin network*. IEEE International Conference on Peer-to-Peer Computing (P2P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/p2p.2013.6688704).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "decker-2013-information-propagation",
  "type": "paper-conference",
  "title": "Information propagation in the Bitcoin network",
  "author": [
    {
      "given": "Christian",
      "family": "Decker"
    },
    {
      "given": "Roger P.",
      "family": "Wattenhofer"
    }
  ],
  "container-title": "IEEE International Conference on Peer-to-Peer Computing (P2P)",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1109/p2p.2013.6688704",
  "DOI": "10.1109/p2p.2013.6688704"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/p2p.2013.6688704`, OpenAlex `W2057248704`). Inspected abstract and bibliographic scope (771 characters of registry abstract text; `1438` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `870b928d00bab823b288293dd667f5ccccf13367679a0a4fb2dba0bf1b97abfd`) are staged outside version control under gitignored `literature/downloads/metadata/decker-2013-information-propagation.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Decker & Wattenhofer P2P'13 empirical block propagation delay and orphan-fork measurement. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
