---
title: "Refined Bitcoin Security-Latency Under Network Delay"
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
reference_key: "doger-2024-refined-bitcoin-security"
---
# Refined Bitcoin Security-Latency Under Network Delay

This record registers and evaluates *Refined Bitcoin Security-Latency Under Network Delay* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Doger, M., & Ulukuş, Ş. (2024). *Refined Bitcoin Security-Latency Under Network Delay*. IEEE Transactions on Information Theory. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tit.2024.3447576).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "doger-2024-refined-bitcoin-security",
  "type": "article-journal",
  "title": "Refined Bitcoin Security-Latency Under Network Delay",
  "author": [
    {
      "given": "Mustafa",
      "family": "Doger"
    },
    {
      "given": "\u015eennur",
      "family": "Uluku\u015f"
    }
  ],
  "container-title": "IEEE Transactions on Information Theory",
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
  "URL": "https://doi.org/10.1109/tit.2024.3447576",
  "DOI": "10.1109/tit.2024.3447576"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tit.2024.3447576`, arXiv `2212.01372`, OpenAlex `W4401991105`). Inspected abstract and bibliographic scope (672 characters of registry abstract text; `14` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `330146` bytes, SHA-256 `1de02e9e8fae65bc0f6dccae7f9568d2b7dbd0898a34381ec9f85c9e265976d1`) and full registry metadata snapshot (SHA-256 `bd299808046c0efc29037c704bb911f1d685144e74a4e0184553b92d0e431ec3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
