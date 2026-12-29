---
title: "The Economic Limits of Permissionless Consensus"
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
reference_key: "budish-2024-economic-limits-permissionless"
---
# The Economic Limits of Permissionless Consensus

This record registers and evaluates *The Economic Limits of Permissionless Consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Budish, E. B., Lewis-Pye, A., & Roughgarden, T. (2024). *The Economic Limits of Permissionless Consensus*. ACM Conference on Economics and Computation (EC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3670865.3673548).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "budish-2024-economic-limits-permissionless",
  "type": "paper-conference",
  "title": "The Economic Limits of Permissionless Consensus",
  "author": [
    {
      "given": "Eric B.",
      "family": "Budish"
    },
    {
      "given": "Andrew",
      "family": "Lewis-Pye"
    },
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "container-title": "ACM Conference on Economics and Computation (EC)",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1145/3670865.3673548",
  "DOI": "10.1145/3670865.3673548"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3670865.3673548`, OpenAlex `W4405487239`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `36` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1051768` bytes, SHA-256 `3c161b65a59ed71500d3a601619e7e3d27505db9f20899cfe8dd26ea554091ff`) and full registry metadata snapshot (SHA-256 `15f2d25bcb1ce9d97e6c95bc1bacf6d3703eafecef63763c7924d05c01c82a47`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Budish, Lewis-Pye, & Roughgarden (ACM EC 2024, DOI 10.1145/3670865.3673548; archival journal version in SIAM Journal on Computing 2026, DOI 10.1137/24m1677514): impossibility and collateral/energy cost bounds for permissionless consensus under Byzantine and economic adversaries. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
