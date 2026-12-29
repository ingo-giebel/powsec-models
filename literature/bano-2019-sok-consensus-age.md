---
title: "SoK: Consensus in the Age of Blockchains"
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
reference_key: "bano-2019-sok-consensus-age"
---
# SoK: Consensus in the Age of Blockchains

This record registers and evaluates *SoK: Consensus in the Age of Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bano, S., Sonnino, A., Al-Bassam, M., Azouvi, S., McCorry, P., Meiklejohn, S., & Danezis, G. (2019). *SoK: Consensus in the Age of Blockchains*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3318041.3355458).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bano-2019-sok-consensus-age",
  "type": "paper-conference",
  "title": "SoK: Consensus in the Age of Blockchains",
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
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1145/3318041.3355458",
  "DOI": "10.1145/3318041.3355458"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3318041.3355458`, OpenAlex `W2981750966`). Inspected abstract and bibliographic scope (1185 characters of registry abstract text; `379` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `684022` bytes, SHA-256 `dc552b2894fee1d0f8cdacd9a218c1cda839b295634c164201b4fa94a2ec77ea`) and full registry metadata snapshot (SHA-256 `f524991ac0a11f2b78e5d10749c2c490c493d224617be10eb47bb445957844ff`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Preprint provenance: the arXiv edition *Consensus in the Age of Blockchains* (2017, arXiv `1711.03936`, DOI `10.48550/arxiv.1711.03936`) was screened as a duplicate preprint edition and merged into this archival record, so the corpus counts the work once.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `87/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
