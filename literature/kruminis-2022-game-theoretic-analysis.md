---
title: "Game-Theoretic Analysis of an Exclusively Transaction-Fee Reward Blockchain System"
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
reference_key: "kruminis-2022-game-theoretic-analysis"
---
# Game-Theoretic Analysis of an Exclusively Transaction-Fee Reward Blockchain System

This record registers and evaluates *Game-Theoretic Analysis of an Exclusively Transaction-Fee Reward Blockchain System* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kruminis, E., & Navaie, K. (2022). *Game-Theoretic Analysis of an Exclusively Transaction-Fee Reward Blockchain System*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2022.3140921).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kruminis-2022-game-theoretic-analysis",
  "type": "article-journal",
  "title": "Game-Theoretic Analysis of an Exclusively Transaction-Fee Reward Blockchain System",
  "author": [
    {
      "given": "Edvinas",
      "family": "Kruminis"
    },
    {
      "given": "Keivan",
      "family": "Navaie"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2022.3140921",
  "DOI": "10.1109/access.2022.3140921"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2022.3140921`, OpenAlex `W4206406088`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `933612` bytes, SHA-256 `00e845c8905a715dac672044a630c224826aec6c185fb13a23a39dd55a8022bb`) and full registry metadata snapshot (SHA-256 `6f5ae4b05257198b2c9bfe8c462b5e1a9796180a59dfd50512d45231bfd4fa70`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
