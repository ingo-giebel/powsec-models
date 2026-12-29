---
title: "Analysis of Difficulty Control in Bitcoin and Proof-of-Work Blockchains"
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
reference_key: "fullmer-2018-analysis-difficulty-control"
---
# Analysis of Difficulty Control in Bitcoin and Proof-of-Work Blockchains

This record registers and evaluates *Analysis of Difficulty Control in Bitcoin and Proof-of-Work Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fullmer, D., & Morse, A. S. (2018). *Analysis of Difficulty Control in Bitcoin and Proof-of-Work Blockchains*. IEEE Conference on Decision and Control (CDC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/cdc.2018.8619082).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fullmer-2018-analysis-difficulty-control",
  "type": "paper-conference",
  "title": "Analysis of Difficulty Control in Bitcoin and Proof-of-Work Blockchains",
  "author": [
    {
      "given": "Daniel",
      "family": "Fullmer"
    },
    {
      "given": "A. Stephen",
      "family": "Morse"
    }
  ],
  "container-title": "IEEE Conference on Decision and Control (CDC)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1109/cdc.2018.8619082",
  "DOI": "10.1109/cdc.2018.8619082"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/cdc.2018.8619082`, arXiv `1812.10792`, OpenAlex `W2962793713`). Inspected abstract and bibliographic scope (715 characters of registry abstract text; `74` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `294503` bytes, SHA-256 `d029214f0014bc3296df479ad187c27c624b3ca2906e10bf6ddbebc91f701ccc`) and full registry metadata snapshot (SHA-256 `2195132aa667f5a1649cc137b04aee05731d6ad594f40bbc73d2889146e7eec0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Fullmer & Morse CDC'18 exact marginal distribution of retargeted PoW block times. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
