---
title: "SoK: Preconfirmations"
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
reference_key: "botha-2026-sok-preconfirmations"
---
# SoK: Preconfirmations

This record registers and evaluates *SoK: Preconfirmations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Botha, Q., Kyriacou, D., McMenamin, C., Oshitani, L., & Stouka, A. (2026). *SoK: Preconfirmations*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc67748.2026.11575526).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "botha-2026-sok-preconfirmations",
  "type": "paper-conference",
  "title": "SoK: Preconfirmations",
  "author": [
    {
      "given": "Quentin",
      "family": "Botha"
    },
    {
      "given": "Demetris",
      "family": "Kyriacou"
    },
    {
      "given": "Conor",
      "family": "McMenamin"
    },
    {
      "given": "Lin",
      "family": "Oshitani"
    },
    {
      "given": "Aikaterini-Panagiota",
      "family": "Stouka"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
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
  "URL": "https://doi.org/10.1109/icbc67748.2026.11575526",
  "DOI": "10.1109/icbc67748.2026.11575526"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc67748.2026.11575526`, arXiv `2510.02947`, OpenAlex `W7166796408`). Inspected abstract and bibliographic scope (991 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1048718` bytes, SHA-256 `120be072d71f41e3ed233d82bddb6f6b9710b7db519fa2ec8148a52d934420ab`) and full registry metadata snapshot (SHA-256 `e56d7fbb5ec6e2585d9cd4469a3030e43bb8435406de606323a073decec27075`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
