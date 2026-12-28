---
title: "StrongChain: Transparent and Collaborative Proof-of-Work Consensus"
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
reference_key: "sza-2019-strongchain-transparent-proof"
---
# StrongChain: Transparent and Collaborative Proof-of-Work Consensus

This record registers and evaluates *StrongChain: Transparent and Collaborative Proof-of-Work Consensus* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Szałachowski, P., Reijsbergen, D., Homoliak, I., & Sun, S. (2019). *StrongChain: Transparent and Collaborative Proof-of-Work Consensus*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1905.09655).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sza-2019-strongchain-transparent-proof",
  "type": "report",
  "title": "StrongChain: Transparent and Collaborative Proof-of-Work Consensus",
  "author": [
    {
      "given": "Pawe\u0142",
      "family": "Sza\u0142achowski"
    },
    {
      "given": "Dani\u00ebl",
      "family": "Reijsbergen"
    },
    {
      "given": "Ivan",
      "family": "Homoliak"
    },
    {
      "given": "Siwei",
      "family": "Sun"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.48550/arxiv.1905.09655",
  "DOI": "10.48550/arxiv.1905.09655"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1905.09655`, arXiv `1905.09655`, OpenAlex `W2944926814`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `35` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `520011` bytes, SHA-256 `dea7a7391cbd197796b1033dd6c9cf1409d67023f552b67180719aef330cdeab`) and full registry metadata snapshot (SHA-256 `52b418fdc811c930c2a490aed2c1abe66699a764fbb9382c4999f5d96da953fa`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
