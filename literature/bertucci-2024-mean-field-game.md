---
title: "A Mean Field Game Approach to Bitcoin Mining"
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
reference_key: "bertucci-2024-mean-field-game"
---
# A Mean Field Game Approach to Bitcoin Mining

This record registers and evaluates *A Mean Field Game Approach to Bitcoin Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bertucci, C., Bertucci, L., Lasry, J., & Lions, P. (2024). *A Mean Field Game Approach to Bitcoin Mining*. SIAM Journal on Financial Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/23m1617813).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bertucci-2024-mean-field-game",
  "type": "article-journal",
  "title": "A Mean Field Game Approach to Bitcoin Mining",
  "author": [
    {
      "given": "Charles",
      "family": "Bertucci"
    },
    {
      "given": "Louis",
      "family": "Bertucci"
    },
    {
      "given": "Jean\u2010Michel",
      "family": "Lasry"
    },
    {
      "given": "Pierre\u2010Louis",
      "family": "Lions"
    }
  ],
  "container-title": "SIAM Journal on Financial Mathematics",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1137/23m1617813",
  "DOI": "10.1137/23m1617813"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/23m1617813`, arXiv `2004.08167`, OpenAlex `W3123057901`). Inspected abstract and bibliographic scope (856 characters of registry abstract text; `38` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `840314` bytes, SHA-256 `8a326aa5d44076e66fcf66f68c06edf049fd4a56998e7b8e05a4032054995b60`) and full registry metadata snapshot (SHA-256 `e82a0432651f73881afdebeca754adb211909000ba69d1c9d2b8b815426a8fbb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
