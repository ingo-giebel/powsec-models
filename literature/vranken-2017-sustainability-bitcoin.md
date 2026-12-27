---
title: "Sustainability of bitcoin and blockchains"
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
reference_key: "vranken-2017-sustainability-bitcoin"
---
# Sustainability of bitcoin and blockchains

This record registers and evaluates *Sustainability of bitcoin and blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vranken, H. (2017). *Sustainability of bitcoin and blockchains*. Current Opinion in Environmental Sustainability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cosust.2017.04.011).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vranken-2017-sustainability-bitcoin",
  "type": "article-journal",
  "title": "Sustainability of bitcoin and blockchains",
  "author": [
    {
      "given": "Harald",
      "family": "Vranken"
    }
  ],
  "container-title": "Current Opinion in Environmental Sustainability",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1016/j.cosust.2017.04.011",
  "DOI": "10.1016/j.cosust.2017.04.011"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cosust.2017.04.011`, OpenAlex `W2617729518`). Inspected registry bibliographic record, venue classification, and citation metadata (`682` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f7e407dfd53480d27ba5a95682ef7ca31ba3bc8c861dab7a8312731719392b09`) are staged outside version control under gitignored `literature/downloads/metadata/vranken-2017-sustainability-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `24/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
