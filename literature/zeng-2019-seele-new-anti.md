---
title: "Seele's New Anti-ASIC Consensus Algorithm with Emphasis on Matrix Computation"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zeng-2019-seele-new-anti"
---
# Seele's New Anti-ASIC Consensus Algorithm with Emphasis on Matrix Computation

This record registers and evaluates *Seele's New Anti-ASIC Consensus Algorithm with Emphasis on Matrix Computation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zeng, L., Xin, S., Xu, A., Pang, T., Yang, T., & Zheng, M. (2019). *Seele's New Anti-ASIC Consensus Algorithm with Emphasis on Matrix Computation*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1905.04565).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zeng-2019-seele-new-anti",
  "type": "report",
  "title": "Seele's New Anti-ASIC Consensus Algorithm with Emphasis on Matrix Computation",
  "author": [
    {
      "given": "Luke",
      "family": "Zeng"
    },
    {
      "given": "Shawn",
      "family": "Xin"
    },
    {
      "given": "Avadesian",
      "family": "Xu"
    },
    {
      "given": "Thomas",
      "family": "Pang"
    },
    {
      "given": "Tim",
      "family": "Yang"
    },
    {
      "given": "Maolin",
      "family": "Zheng"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1905.04565",
  "DOI": "10.48550/arxiv.1905.04565"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1905.04565`, arXiv `1905.04565`, OpenAlex `W2944539888`). Inspected abstract and bibliographic scope (639 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `619605` bytes, SHA-256 `b7a4773ff5b740ae6cc8be4021d80d7e3b20058d6fdbdd67b83018cde0fddbb0`) and full registry metadata snapshot (SHA-256 `d5c31560b7069d0852953536482a2e2d85bcb936bb792900c508973cb2f04f70`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `22/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
