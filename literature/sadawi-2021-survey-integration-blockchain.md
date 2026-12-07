---
title: "A Survey on the Integration of Blockchain With IoT to Enhance Performance and Eliminate Challenges"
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
reference_key: "sadawi-2021-survey-integration-blockchain"
---
# A Survey on the Integration of Blockchain With IoT to Enhance Performance and Eliminate Challenges

This record registers and evaluates *A Survey on the Integration of Blockchain With IoT to Enhance Performance and Eliminate Challenges* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sadawi, A. A., Hassan, M. S., & Ndiaye, M. (2021). *A Survey on the Integration of Blockchain With IoT to Enhance Performance and Eliminate Challenges*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2021.3070555).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sadawi-2021-survey-integration-blockchain",
  "type": "article-journal",
  "title": "A Survey on the Integration of Blockchain With IoT to Enhance Performance and Eliminate Challenges",
  "author": [
    {
      "given": "Alia Al",
      "family": "Sadawi"
    },
    {
      "given": "Mohamed S.",
      "family": "Hassan"
    },
    {
      "given": "Malick",
      "family": "Ndiaye"
    }
  ],
  "container-title": "IEEE Access",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1109/access.2021.3070555",
  "DOI": "10.1109/access.2021.3070555"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2021.3070555`, OpenAlex `W3154529651`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `265` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1905177` bytes, SHA-256 `a642c39a97c3bb11be7fee56223f805fabaa5a9d187e2a6fffd016f39fc1f535`) and full registry metadata snapshot (SHA-256 `6bce638d85dae85c20ca08717cc1812e4014f3a7400434fb0216ecab0856c606`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
