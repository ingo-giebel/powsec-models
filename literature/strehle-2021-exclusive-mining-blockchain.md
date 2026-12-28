---
title: "Exclusive Mining of blockchain transactions"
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
reference_key: "strehle-2021-exclusive-mining-blockchain"
---
# Exclusive Mining of blockchain transactions

This record registers and evaluates *Exclusive Mining of blockchain transactions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Strehle, E., & Ante, L. (2021). *Exclusive Mining of blockchain transactions*. Wissenschaftliche Berichte / Scientific Reports (Hochschule Mittweida). Retrieved December 7, 2026, from [primary source](https://doi.org/10.48446/opus-11870).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "strehle-2021-exclusive-mining-blockchain",
  "type": "paper-conference",
  "title": "Exclusive Mining of blockchain transactions",
  "author": [
    {
      "given": "Elias",
      "family": "Strehle"
    },
    {
      "given": "Lennart",
      "family": "Ante"
    }
  ],
  "container-title": "Wissenschaftliche Berichte / Scientific Reports (Hochschule Mittweida)",
  "publisher": "Hochschule Mittweida",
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
  "URL": "https://doi.org/10.48446/opus-11870",
  "DOI": "10.48446/opus-11870"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48446/opus-11870`, OpenAlex `W3169138452`). Inspected abstract and bibliographic scope (1102 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `748502` bytes, SHA-256 `f5b7ada5f1236e1048452c2ed8d53f3535c663269e297d442d3a09b0dc4988ba`) and full registry metadata snapshot (SHA-256 `60113d896ec8c6eed152f85f2ea849c6dc693b6c5152c7535991500954087198`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
