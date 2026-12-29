---
title: "Blockchain Mining Games"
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
reference_key: "kiayias-2016-blockchain-mining-games"
---
# Blockchain Mining Games

This record registers and evaluates *Blockchain Mining Games* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kiayias, A., Koutsoupias, E., Kyropoulou, M., & Tselekounis, Y. (2016). *Blockchain Mining Games*. ACM Conference on Economics and Computation (EC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2940716.2940773).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kiayias-2016-blockchain-mining-games",
  "type": "paper-conference",
  "title": "Blockchain Mining Games",
  "author": [
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Elias",
      "family": "Koutsoupias"
    },
    {
      "given": "Maria",
      "family": "Kyropoulou"
    },
    {
      "given": "Yiannis",
      "family": "Tselekounis"
    }
  ],
  "container-title": "ACM Conference on Economics and Computation (EC)",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1145/2940716.2940773",
  "DOI": "10.1145/2940716.2940773"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2940716.2940773`, arXiv `1607.02420`, OpenAlex `W2465219533`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `302` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `383778` bytes, SHA-256 `50bcb30aed8379cb31ab09c53d7dd418a3785c41546396f02300be0c19a814b1`) and full registry metadata snapshot (SHA-256 `f30098fbedd5c7d8fd18625a9973ea460180ddf92dba7e52e43494c2e0fa01e9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Kiayias et al. EC'16 blockchain mining games. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
