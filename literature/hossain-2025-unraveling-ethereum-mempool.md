---
title: "Unraveling Ethereum’s Mempool: The Impact of Fee Fairness, Transaction Prioritization, and Consensus Efficiency"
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
reference_key: "hossain-2025-unraveling-ethereum-mempool"
---
# Unraveling Ethereum’s Mempool: The Impact of Fee Fairness, Transaction Prioritization, and Consensus Efficiency

This record registers and evaluates *Unraveling Ethereum’s Mempool: The Impact of Fee Fairness, Transaction Prioritization, and Consensus Efficiency* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hossain, S. M. M., & Altarawneh, A. (2025). *Unraveling Ethereum’s Mempool: The Impact of Fee Fairness, Transaction Prioritization, and Consensus Efficiency*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc64466.2025.11185068).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hossain-2025-unraveling-ethereum-mempool",
  "type": "paper-conference",
  "title": "Unraveling Ethereum\u2019s Mempool: The Impact of Fee Fairness, Transaction Prioritization, and Consensus Efficiency",
  "author": [
    {
      "given": "S M Mostaq",
      "family": "Hossain"
    },
    {
      "given": "Amani",
      "family": "Altarawneh"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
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
  "URL": "https://doi.org/10.1109/icbc64466.2025.11185068",
  "DOI": "10.1109/icbc64466.2025.11185068"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc64466.2025.11185068`, arXiv `2506.07988`, OpenAlex `W4414909438`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `925632` bytes, SHA-256 `86b7afa7851bb08e1df6028787d9095a96f99a1197c3e2acb834580f2042b87d`) and full registry metadata snapshot (SHA-256 `ff652ddccb1c0a27347c18fff41f50568c1d2496891966d33ddf862aa9c45a5b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
