---
title: "Agent-based Modeling of Bitcoin Consensus without Block Rewards"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kraner-2022-agent-modeling-bitcoin"
---
# Agent-based Modeling of Bitcoin Consensus without Block Rewards

This record registers and evaluates *Agent-based Modeling of Bitcoin Consensus without Block Rewards* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kraner, B., Li, S., Teixeira, A. S., & Tessone, C. J. (2022). *Agent-based Modeling of Bitcoin Consensus without Block Rewards*. IEEE International Conference on Blockchain (Blockchain). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/blockchain55522.2022.00015).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kraner-2022-agent-modeling-bitcoin",
  "type": "article-journal",
  "title": "Agent-based Modeling of Bitcoin Consensus without Block Rewards",
  "author": [
    {
      "given": "Benjamin",
      "family": "Kraner"
    },
    {
      "given": "Shengnan",
      "family": "Li"
    },
    {
      "given": "Andreia Sofia",
      "family": "Teixeira"
    },
    {
      "given": "Claudio Juan",
      "family": "Tessone"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain (Blockchain)",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1109/blockchain55522.2022.00015",
  "DOI": "10.1109/blockchain55522.2022.00015"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/blockchain55522.2022.00015`, OpenAlex `W4296442904`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `15` recorded scholarly citations at verification). A verified local artifact (`text/html`, `4434` bytes, SHA-256 `289d5b2c84a521a97b2ce541719995369c2531e1d03c7d6b07cc3a8ca9f57b67`) and full registry metadata snapshot (SHA-256 `a8d8dce92dffc7e353c59ef7e59924182769db46ca9cd39670ca2bd21b4be55f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Kraner-Li-Teixeira agent-based simulation of Bitcoin stability without block subsidies. Methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
