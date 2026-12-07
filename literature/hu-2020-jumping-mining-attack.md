---
title: "A Jumping Mining Attack and Solution"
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
reference_key: "hu-2020-jumping-mining-attack"
---
# A Jumping Mining Attack and Solution

This record registers and evaluates *A Jumping Mining Attack and Solution* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hu, M., Chen, J., Gan, W., & Chen, C. (2020). *A Jumping Mining Attack and Solution*. arXiv Preprint (2008.08184). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2008.08184).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hu-2020-jumping-mining-attack",
  "type": "report",
  "title": "A Jumping Mining Attack and Solution",
  "author": [
    {
      "given": "Muchuang",
      "family": "Hu"
    },
    {
      "given": "Jiahui",
      "family": "Chen"
    },
    {
      "given": "Wensheng",
      "family": "Gan"
    },
    {
      "given": "Chien-Ming",
      "family": "Chen"
    }
  ],
  "container-title": "arXiv Preprint (2008.08184)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://arxiv.org/abs/2008.08184",
  "DOI": "10.1007/s10489-020-01866-2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.1007/s10489-020-01866-2`, arXiv `2008.08184`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `421908` bytes, SHA-256 `4eb5d8c401ff972893a753aa0edfea399e2eff399a4e9fd289ee7927e93e056a`) and full registry metadata snapshot (SHA-256 `ad6815cb66409afbec5232c5eea701f5fa1276e3f2d91952fea640c3575cb344`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `22/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
