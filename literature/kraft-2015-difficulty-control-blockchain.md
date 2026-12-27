---
title: "Difficulty control for blockchain-based consensus systems"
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
reference_key: "kraft-2015-difficulty-control-blockchain"
---
# Difficulty control for blockchain-based consensus systems

This record registers and evaluates *Difficulty control for blockchain-based consensus systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kraft, D. (2016). *Difficulty control for blockchain-based consensus systems*. Peer-to-Peer Networking and Applications, *9*(2), 397-413. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s12083-015-0347-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kraft-2015-difficulty-control-blockchain",
  "type": "article-journal",
  "title": "Difficulty control for blockchain-based consensus systems",
  "author": [
    {
      "given": "Daniel",
      "family": "Kraft"
    }
  ],
  "container-title": "Peer-to-Peer Networking and Applications",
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
  "URL": "https://doi.org/10.1007/s12083-015-0347-x",
  "DOI": "10.1007/s12083-015-0347-x",
  "volume": "9",
  "issue": "2",
  "page": "397-413"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s12083-015-0347-x`, OpenAlex `W2092068344`). Inspected registry bibliographic record, venue classification, and citation metadata (`374` recorded citations at verification). A verified local artifact (`application/pdf`, `467598` bytes, SHA-256 `0da982bfff674f737aa2b43de5c1148bf4b80751c74587f026e161ee1183dcb1`) and full registry metadata snapshot (SHA-256 `728dfd2d0db0b53188fc4eb71454049e8183b76c5fe9f01b8c815fb59b56bb67`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Kraft (2016) non-stationary inhomogeneous Poisson block-arrival derivation proving systematic block-time drift under exponential hashrate trends and discrete retarget intervals. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
