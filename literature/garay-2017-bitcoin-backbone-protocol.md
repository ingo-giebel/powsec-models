---
title: "The Bitcoin Backbone Protocol with Chains of Variable Difficulty"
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
reference_key: "garay-2017-bitcoin-backbone-protocol"
---
# The Bitcoin Backbone Protocol with Chains of Variable Difficulty

This record registers and evaluates *The Bitcoin Backbone Protocol with Chains of Variable Difficulty* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Garay, J. A., Kiayias, A., & Leonardos, N. (2017). *The Bitcoin Backbone Protocol with Chains of Variable Difficulty*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-319-63688-7_10).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "garay-2017-bitcoin-backbone-protocol",
  "type": "paper-conference",
  "title": "The Bitcoin Backbone Protocol with Chains of Variable Difficulty",
  "author": [
    {
      "given": "Juan A.",
      "family": "Garay"
    },
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Nikos",
      "family": "Leonardos"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-319-63688-7_10",
  "DOI": "10.1007/978-3-319-63688-7_10"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-319-63688-7_10`, OpenAlex `W2571698069`). Inspected registry bibliographic record, venue classification, and citation metadata (`279` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `60112ee2f8f37308e0c3ac812a32b9ad3b3d698ad641042a4d8f6b44180f53ad`) are staged outside version control under gitignored `literature/downloads/metadata/garay-2017-bitcoin-backbone-protocol.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Garay-Kiayias-Leonardos CRYPTO'17 formal PoW security proof for chains of variable difficulty. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
