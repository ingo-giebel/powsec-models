---
title: "Playing the MEV Game on a First-Come-First-Served Blockchain"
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
reference_key: "z-2024-playing-mev-game"
---
# Playing the MEV Game on a First-Come-First-Served Blockchain

This record registers and evaluates *Playing the MEV Game on a First-Come-First-Served Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Öz, B., Gebele, J., Singh, P., Rezabek, F., & Matthes, F. (2024). *Playing the MEV Game on a First-Come-First-Served Blockchain*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc59979.2024.10634397).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "z-2024-playing-mev-game",
  "type": "paper-conference",
  "title": "Playing the MEV Game on a First-Come-First-Served Blockchain",
  "author": [
    {
      "given": "Burak",
      "family": "\u00d6z"
    },
    {
      "given": "Jonas",
      "family": "Gebele"
    },
    {
      "given": "Parshant",
      "family": "Singh"
    },
    {
      "given": "Filip",
      "family": "Rezabek"
    },
    {
      "given": "Florian",
      "family": "Matthes"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1109/icbc59979.2024.10634397",
  "DOI": "10.1109/icbc59979.2024.10634397"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc59979.2024.10634397`, arXiv `2401.07992`, OpenAlex `W4401719212`). Inspected abstract and bibliographic scope (961 characters of registry abstract text; `9` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2623211` bytes, SHA-256 `a8f5aa184aa221d969de45528dbeeb28a449c4fb485eb98abba0b2e728f15cfd`) and full registry metadata snapshot (SHA-256 `3f64c41e04fb87670af73000a1b03824ddd6d3ac5f02c95a0cad126ee065ab6f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
