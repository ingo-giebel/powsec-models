---
title: "The Quest for Scalable Blockchain Fabric: Proof-of-Work vs. BFT Replication"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "vukoli-2016-quest-scalable-blockchain"
---
# The Quest for Scalable Blockchain Fabric: Proof-of-Work vs. BFT Replication

This record registers and evaluates *The Quest for Scalable Blockchain Fabric: Proof-of-Work vs. BFT Replication* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vukolić, M. (2016). *The Quest for Scalable Blockchain Fabric: Proof-of-Work vs. BFT Replication*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-319-39028-4_9).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vukoli-2016-quest-scalable-blockchain",
  "type": "paper-conference",
  "title": "The Quest for Scalable Blockchain Fabric: Proof-of-Work vs. BFT Replication",
  "author": [
    {
      "given": "Marko",
      "family": "Vukoli\u0107"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1007/978-3-319-39028-4_9",
  "DOI": "10.1007/978-3-319-39028-4_9"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-319-39028-4_9`, OpenAlex `W2486460265`). Inspected registry bibliographic record, venue classification, and citation metadata (`1354` recorded citations at verification). A verified local artifact (`application/pdf`, `367975` bytes, SHA-256 `adfaf1c5e469864796209a9d674e9d900c38e9789b611c12b1a80b440a1fd0f5`) and full registry metadata snapshot (SHA-256 `e2322c76a39c1e3c2ee6c3298b20eb19db2f9e3e6d449c32c9afd2e10fb801cf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
