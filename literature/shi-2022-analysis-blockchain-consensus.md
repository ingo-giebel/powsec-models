---
title: "Analysis on Blockchain Consensus Mechanism Based on Proof of Work and Proof of Stake"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "shi-2022-analysis-blockchain-consensus"
---
# Analysis on Blockchain Consensus Mechanism Based on Proof of Work and Proof of Stake

This record registers and evaluates *Analysis on Blockchain Consensus Mechanism Based on Proof of Work and Proof of Stake* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yan, S. (2022). *Analysis on Blockchain Consensus Mechanism Based on Proof of Work and Proof of Stake*. International Conference on Data Analytics, Computing and Artificial Intelligence (ICDACAI). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icdacai57211.2022.00098).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shi-2022-analysis-blockchain-consensus",
  "type": "paper-conference",
  "title": "Analysis on Blockchain Consensus Mechanism Based on Proof of Work and Proof of Stake",
  "author": [
    {
      "given": "Shi",
      "family": "Yan"
    }
  ],
  "container-title": "International Conference on Data Analytics, Computing and Artificial Intelligence (ICDACAI)",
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
  "URL": "https://doi.org/10.1109/icdacai57211.2022.00098",
  "DOI": "10.1109/icdacai57211.2022.00098"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icdacai57211.2022.00098`, arXiv `2209.11545`, OpenAlex `W4312749043`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `49` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `407282` bytes, SHA-256 `22077f24199ac5f04895b44d842c41886e0c6531529531b75fb2ebdb360cb9ea`) and full registry metadata snapshot (SHA-256 `c7fd3117ea5f782723d9a172c20ef5058da64be25aa3b3c407a7a3b61456330d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
