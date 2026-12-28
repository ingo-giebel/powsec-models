---
title: "Local Bitcoin Network Simulator for Performance Evaluation using Lightweight Virtualization"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "alsahan-2020-local-bitcoin-network"
---
# Local Bitcoin Network Simulator for Performance Evaluation using Lightweight Virtualization

This record registers and evaluates *Local Bitcoin Network Simulator for Performance Evaluation using Lightweight Virtualization* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alsahan, L., Lasla, N., & Abdallah, M. (2020). *Local Bitcoin Network Simulator for Performance Evaluation using Lightweight Virtualization*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2002.01243), DOI [10.48550/arxiv.2002.01243](https://doi.org/10.48550/arxiv.2002.01243).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alsahan-2020-local-bitcoin-network",
  "type": "report",
  "title": "Local Bitcoin Network Simulator for Performance Evaluation using Lightweight Virtualization",
  "author": [
    {
      "given": "Lina",
      "family": "Alsahan"
    },
    {
      "given": "Noureddine",
      "family": "Lasla"
    },
    {
      "given": "Mohamed",
      "family": "Abdallah"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2002.01243",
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
  "URL": "https://arxiv.org/abs/2002.01243",
  "DOI": "10.48550/arxiv.2002.01243"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2002.01243`, arXiv `2002.01243`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `26` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `894605` bytes, SHA-256 `237a94cf29162cdc5dc64f73e2bf58fc49ca83ee00e0fe789bbcf80df2ad778f`) and full registry metadata snapshot (SHA-256 `3be602c64f268625bd149a7cbca7eabd56cbe11e41c14291f2f8f52eb44c18b9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `64/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
