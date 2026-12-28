---
title: "Blockchain Consensus Algorithms: A Survey"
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
reference_key: "ferdous-2020-blockchain-consensus-survey"
---
# Blockchain Consensus Algorithms: A Survey

This record registers and evaluates *Blockchain Consensus Algorithms: A Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ferdous, M. S., Chowdhury, M. J. M., Hoque, M. A., & Colman, A. (2020). *Blockchain Consensus Algorithms: A Survey*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2001.07091).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ferdous-2020-blockchain-consensus-survey",
  "type": "report",
  "title": "Blockchain Consensus Algorithms: A Survey",
  "author": [
    {
      "given": "Md Sadek",
      "family": "Ferdous"
    },
    {
      "given": "Mohammad Jabed Morshed",
      "family": "Chowdhury"
    },
    {
      "given": "Mohammad Asadul",
      "family": "Hoque"
    },
    {
      "given": "Alan",
      "family": "Colman"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.48550/arxiv.2001.07091",
  "DOI": "10.48550/arxiv.2001.07091"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2001.07091`, arXiv `2001.07091`, OpenAlex `W4287902712`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `217` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1600918` bytes, SHA-256 `166911d2777a98c3b76126fa0330d9a887a1089852e8691b11f450adcd419f18`) and full registry metadata snapshot (SHA-256 `4160b2e788a65da1b972628ad2305a7657f3632e9382687b75b4a66039e2e49c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
