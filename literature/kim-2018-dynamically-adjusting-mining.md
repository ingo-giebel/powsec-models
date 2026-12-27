---
title: "Dynamically Adjusting the Mining Capacity in Cryptocurrency with Binary Blockchain"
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
reference_key: "kim-2018-dynamically-adjusting-mining"
---
# Dynamically Adjusting the Mining Capacity in Cryptocurrency with Binary Blockchain

This record registers and evaluates *Dynamically Adjusting the Mining Capacity in Cryptocurrency with Binary Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kim, Y., & Jo, J. (2018). *Dynamically Adjusting the Mining Capacity in Cryptocurrency with Binary Blockchain*. The International journal of networked and distributed computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2991/ijndc.2018.6.1.5).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kim-2018-dynamically-adjusting-mining",
  "type": "article-journal",
  "title": "Dynamically Adjusting the Mining Capacity in Cryptocurrency with Binary Blockchain",
  "author": [
    {
      "given": "Yoohwan",
      "family": "Kim"
    },
    {
      "given": "Ju-Yeon",
      "family": "Jo"
    }
  ],
  "container-title": "The International journal of networked and distributed computing",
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
  "URL": "https://doi.org/10.2991/ijndc.2018.6.1.5",
  "DOI": "10.2991/ijndc.2018.6.1.5"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2991/ijndc.2018.6.1.5`, OpenAlex `W2806799586`). Inspected abstract and bibliographic scope (1088 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `516201` bytes, SHA-256 `6a5759864bf6e87192c23aa4afa2743fdbcd7bb0c60a5b9df24ac313e47add84`) and full registry metadata snapshot (SHA-256 `e50593b222fcf75ab6c0e1d9c7cc48149ca7733e3d44bc68795cf17b40421d02`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
