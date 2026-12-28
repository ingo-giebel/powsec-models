---
title: "Babylon: Reusing Bitcoin Mining to Enhance Proof-of-Stake Security"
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
reference_key: "tas-2022-babylon-reusing-bitcoin"
---
# Babylon: Reusing Bitcoin Mining to Enhance Proof-of-Stake Security

This record registers and evaluates *Babylon: Reusing Bitcoin Mining to Enhance Proof-of-Stake Security* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tas, E. N., Tse, D. N. C., Yu, F., & Kannan, S. (2022). *Babylon: Reusing Bitcoin Mining to Enhance Proof-of-Stake Security*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2201.07946).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tas-2022-babylon-reusing-bitcoin",
  "type": "report",
  "title": "Babylon: Reusing Bitcoin Mining to Enhance Proof-of-Stake Security",
  "author": [
    {
      "given": "Ertem Nusret",
      "family": "Tas"
    },
    {
      "given": "David N. C.",
      "family": "Tse"
    },
    {
      "given": "Fisher",
      "family": "Yu"
    },
    {
      "given": "Sreeram",
      "family": "Kannan"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2201.07946",
  "DOI": "10.48550/arxiv.2201.07946"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2201.07946`, arXiv `2201.07946`, OpenAlex `W4221141964`). Inspected abstract and bibliographic scope (1067 characters of registry abstract text; `25` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2217456` bytes, SHA-256 `94e82a643a5c9d4d29a5bfea0d0a052345d48c7487cea05c5758c33e3a2140d6`) and full registry metadata snapshot (SHA-256 `0f6ddf18c0dc95657268f8e31ea96102721948a5c5386380160fc05cdb6d349c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
