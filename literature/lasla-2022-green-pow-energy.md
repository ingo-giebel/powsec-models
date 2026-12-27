---
title: "Green-PoW: An energy-efficient blockchain Proof-of-Work consensus algorithm"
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
reference_key: "lasla-2022-green-pow-energy"
---
# Green-PoW: An energy-efficient blockchain Proof-of-Work consensus algorithm

This record registers and evaluates *Green-PoW: An energy-efficient blockchain Proof-of-Work consensus algorithm* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lasla, N., Alsahan, L., Abdallah, M. M., & Younis, M. (2022). *Green-PoW: An energy-efficient blockchain Proof-of-Work consensus algorithm*. Computer Networks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.comnet.2022.109118).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lasla-2022-green-pow-energy",
  "type": "article-journal",
  "title": "Green-PoW: An energy-efficient blockchain Proof-of-Work consensus algorithm",
  "author": [
    {
      "given": "Noureddine",
      "family": "Lasla"
    },
    {
      "given": "Lina",
      "family": "Alsahan"
    },
    {
      "given": "Mohamed M.",
      "family": "Abdallah"
    },
    {
      "given": "Mohamed",
      "family": "Younis"
    }
  ],
  "container-title": "Computer Networks",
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
  "URL": "https://doi.org/10.1016/j.comnet.2022.109118",
  "DOI": "10.1016/j.comnet.2022.109118"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.comnet.2022.109118`, arXiv `2007.04086`, OpenAlex `W3040708662`). Inspected registry bibliographic record, venue classification, and citation metadata (`210` recorded citations at verification). A verified local artifact (`application/pdf`, `240975` bytes, SHA-256 `c26a7245744f4de7a468e8582e17d8228f5179f616ff344a7f401efc017ca05e`) and full registry metadata snapshot (SHA-256 `eb979d503213beb889be3592481b462c963ea747690f110d376b7d978890e084`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `22/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
