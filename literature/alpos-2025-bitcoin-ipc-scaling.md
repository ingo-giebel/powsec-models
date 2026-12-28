---
title: "Bitcoin-IPC: Scaling Bitcoin with a Network of Proof-of-Stake Subnets"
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
reference_key: "alpos-2025-bitcoin-ipc-scaling"
---
# Bitcoin-IPC: Scaling Bitcoin with a Network of Proof-of-Stake Subnets

This record registers and evaluates *Bitcoin-IPC: Scaling Bitcoin with a Network of Proof-of-Stake Subnets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alpos, O., Mitrovski, J., Papameletiou, T., Ristić, N., Zindros, D., & Vukolić, M. (2025). *Bitcoin-IPC: Scaling Bitcoin with a Network of Proof-of-Stake Subnets*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2512.23439).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alpos-2025-bitcoin-ipc-scaling",
  "type": "report",
  "title": "Bitcoin-IPC: Scaling Bitcoin with a Network of Proof-of-Stake Subnets",
  "author": [
    {
      "given": "Orestis",
      "family": "Alpos"
    },
    {
      "given": "Jakov",
      "family": "Mitrovski"
    },
    {
      "given": "Themis",
      "family": "Papameletiou"
    },
    {
      "given": "Nikola",
      "family": "Risti\u0107"
    },
    {
      "given": "Dionysis",
      "family": "Zindros"
    },
    {
      "given": "Marko",
      "family": "Vukoli\u0107"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2512.23439",
  "DOI": "10.48550/arxiv.2512.23439"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2512.23439`, arXiv `2512.23439`, OpenAlex `W7117754123`). Inspected abstract and bibliographic scope (1092 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1078569` bytes, SHA-256 `f6cd989289571759d8d38e3ce0f65237a9cd329c13a91c68f94c332de7173080`) and full registry metadata snapshot (SHA-256 `feb27af59c4c5030eabff0a3b2301d61c089466755ab506254337bc835a7d53f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
