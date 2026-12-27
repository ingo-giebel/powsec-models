---
title: "Towards Robust Blockchain Systems: From Fair Consensus to Verifiable Data Access"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sun-2026-towards-robust-blockchain"
---
# Towards Robust Blockchain Systems: From Fair Consensus to Verifiable Data Access

This record registers and evaluates *Towards Robust Blockchain Systems: From Fair Consensus to Verifiable Data Access* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sun, W. (2026). *Towards Robust Blockchain Systems: From Fair Consensus to Verifiable Data Access*. The Hong Kong University of Science and Technology (Thesis). Retrieved December 7, 2026, from [primary source](https://doi.org/10.14711/thesis-hdl171508).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sun-2026-towards-robust-blockchain",
  "type": "thesis",
  "title": "Towards Robust Blockchain Systems: From Fair Consensus to Verifiable Data Access",
  "author": [
    {
      "given": "Weijie",
      "family": "Sun"
    }
  ],
  "container-title": "The Hong Kong University of Science and Technology (Thesis)",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.14711/thesis-hdl171508",
  "DOI": "10.14711/thesis-hdl171508"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.14711/thesis-hdl171508`, OpenAlex `W7161169586`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `583b4963e62ab03c34dd67aa2bc5f357e02f753221ce0ecc290ad2a992ccac99`) are staged outside version control under gitignored `literature/downloads/metadata/sun-2026-towards-robust-blockchain.json`; direct unauthenticated extractable full-text PDF download was unavailable or access-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
