---
title: "Permissionless Consensus"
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
reference_key: "lewis-2023-permissionless-consensus"
---
# Permissionless Consensus

This record registers and evaluates *Permissionless Consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lewis-Pye, A., & Roughgarden, T. (2023). *Permissionless Consensus*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2304.14701), DOI [10.48550/arxiv.2304.14701](https://doi.org/10.48550/arxiv.2304.14701).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lewis-2023-permissionless-consensus",
  "type": "report",
  "title": "Permissionless Consensus",
  "author": [
    {
      "given": "Andrew",
      "family": "Lewis-Pye"
    },
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2304.14701",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://arxiv.org/abs/2304.14701",
  "DOI": "10.48550/arxiv.2304.14701"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2304.14701`, arXiv `2304.14701`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `49` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `985105` bytes, SHA-256 `bcc2d3a20dcf9cb3af41b23d33c4d78796df39a01822b70140433ffe101803d4`) and full registry metadata snapshot (SHA-256 `50010d5a4234b39682e8a62539cfb54eba36e5ae52deebdf9f7ea67d3c92237e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Lewis-Pye & Roughgarden (2023) permissionless consensus impossibility and resource-security taxonomy. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
