---
title: "Consensus in the Age of Blockchains"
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
reference_key: "bano-2017-consensus-age-blockchains"
---
# Consensus in the Age of Blockchains

This record registers and evaluates *Consensus in the Age of Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bano, S., Sonnino, A., Al-Bassam, M., Azouvi, S., McCorry, P., Meiklejohn, S., & Danezis, G. (2017). *Consensus in the Age of Blockchains*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1711.03936).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bano-2017-consensus-age-blockchains",
  "type": "report",
  "title": "Consensus in the Age of Blockchains",
  "author": [
    {
      "given": "Shehar",
      "family": "Bano"
    },
    {
      "given": "Alberto",
      "family": "Sonnino"
    },
    {
      "given": "Mustafa",
      "family": "Al-Bassam"
    },
    {
      "given": "Sarah",
      "family": "Azouvi"
    },
    {
      "given": "Patrick",
      "family": "McCorry"
    },
    {
      "given": "Sarah",
      "family": "Meiklejohn"
    },
    {
      "given": "George",
      "family": "Danezis"
    }
  ],
  "container-title": "arXiv",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.48550/arxiv.1711.03936",
  "DOI": "10.48550/arxiv.1711.03936"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1711.03936`, arXiv `1711.03936`, OpenAlex `W2767855054`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `334` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `358251` bytes, SHA-256 `acd735bb0df21ae59ec53af3515fb0737a4235c45291dfcb8f6beda83d8c03b3`) and full registry metadata snapshot (SHA-256 `2aa3e06f0579f4e49f975eeeb223d0298630bfbee69526d94ac9231566862c76`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
