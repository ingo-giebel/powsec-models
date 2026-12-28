---
title: "BLOCKCHAIN TECHNOLOGY"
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
reference_key: "parvin-2025-blockchain-technology"
---
# BLOCKCHAIN TECHNOLOGY

This record registers and evaluates *BLOCKCHAIN TECHNOLOGY* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Parvin, N., Rathod, S., Raman, C. J., Mohammed, A. K., Vanguri, G. L. N., & Sukhi, Y. (2025). *BLOCKCHAIN TECHNOLOGY*. Zenodo. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5281/zenodo.17853661).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "parvin-2025-blockchain-technology",
  "type": "book",
  "title": "BLOCKCHAIN TECHNOLOGY",
  "author": [
    {
      "given": "N.",
      "family": "Parvin"
    },
    {
      "given": "Shrikat",
      "family": "Rathod"
    },
    {
      "given": "C J",
      "family": "Raman"
    },
    {
      "given": "Abdul Khaleeq",
      "family": "Mohammed"
    },
    {
      "given": "G L Narasamba",
      "family": "Vanguri"
    },
    {
      "given": "Y.",
      "family": "Sukhi"
    }
  ],
  "publisher": "Zenodo",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.5281/zenodo.17853661",
  "DOI": "10.5281/zenodo.17853661"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5281/zenodo.17853661`, OpenAlex `W7111288427`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3758344` bytes, SHA-256 `ca799947a32bed32da98f81135bde388ed79faa88102e3b09b32efe21506cf30`) and full registry metadata snapshot (SHA-256 `ee8ffb55b2f55f1111d61f58a4cf3c3cd32831025353ceaaf54f23b85c9531d3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
