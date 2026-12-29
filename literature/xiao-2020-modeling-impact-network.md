---
title: "Modeling the Impact of Network Connectivity on Consensus Security of Proof-of-Work Blockchain"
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
reference_key: "xiao-2020-modeling-impact-network"
---
# Modeling the Impact of Network Connectivity on Consensus Security of Proof-of-Work Blockchain

This record registers and evaluates *Modeling the Impact of Network Connectivity on Consensus Security of Proof-of-Work Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xiao, Y., Zhang, N., Lou, W., & Hou, Y. T. (2020). *Modeling the Impact of Network Connectivity on Consensus Security of Proof-of-Work Blockchain*. IEEE Conference on Computer Communications (INFOCOM). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/infocom41043.2020.9155451).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "xiao-2020-modeling-impact-network",
  "type": "paper-conference",
  "title": "Modeling the Impact of Network Connectivity on Consensus Security of Proof-of-Work Blockchain",
  "author": [
    {
      "given": "Yang",
      "family": "Xiao"
    },
    {
      "given": "Ning",
      "family": "Zhang"
    },
    {
      "given": "Wenjing",
      "family": "Lou"
    },
    {
      "given": "Y. Thomas",
      "family": "Hou"
    }
  ],
  "container-title": "IEEE Conference on Computer Communications (INFOCOM)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1109/infocom41043.2020.9155451",
  "DOI": "10.1109/infocom41043.2020.9155451"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/infocom41043.2020.9155451`, arXiv `2002.08912`, OpenAlex `W3008336424`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `62` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2284606` bytes, SHA-256 `a7cbf19cdb4bb55ba6461b172f405dd11b825ca8b15429bec7c7f1293a112e1f`) and full registry metadata snapshot (SHA-256 `6c64d8339c89c02db352dd52a6199a4d0632ba6cd9ff703e85dbe39a2e3219e7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
