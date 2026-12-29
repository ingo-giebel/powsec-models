---
title: "Bitcoin Under Volatile Block Rewards: How Mempool Statistics Can Influence Bitcoin Mining"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sarenche-2025-bitcoin-volatile-block"
---
# Bitcoin Under Volatile Block Rewards: How Mempool Statistics Can Influence Bitcoin Mining

This record registers and evaluates *Bitcoin Under Volatile Block Rewards: How Mempool Statistics Can Influence Bitcoin Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sarenche, R., Aghabagherloo, A., Nikova⋆, S., & Preneel, B. (2025). *Bitcoin Under Volatile Block Rewards: How Mempool Statistics Can Influence Bitcoin Mining*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3719027.3744875).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sarenche-2025-bitcoin-volatile-block",
  "type": "paper-conference",
  "title": "Bitcoin Under Volatile Block Rewards: How Mempool Statistics Can Influence Bitcoin Mining",
  "author": [
    {
      "given": "Roozbeh",
      "family": "Sarenche"
    },
    {
      "given": "Alireza",
      "family": "Aghabagherloo"
    },
    {
      "given": "Svetla",
      "family": "Nikova\u22c6"
    },
    {
      "given": "Bart",
      "family": "Preneel"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1145/3719027.3744875",
  "DOI": "10.1145/3719027.3744875"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3719027.3744875`, arXiv `2411.11702`, OpenAlex `W4416549498`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `10` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `2437f995ee98c2b272fad43abbaa87972c8c2eae31171a52e7c23cb3b5764a1e`) are staged outside version control under gitignored `literature/downloads/metadata/sarenche-2025-bitcoin-volatile-block.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Sarenche-Aghabagherloo-Nikova CCS'25 frontier variable-difficulty consensus security analysis. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
