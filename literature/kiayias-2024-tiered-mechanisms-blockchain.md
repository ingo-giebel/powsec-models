---
title: "Tiered Mechanisms for Blockchain Transaction Fees"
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
reference_key: "kiayias-2024-tiered-mechanisms-blockchain"
---
# Tiered Mechanisms for Blockchain Transaction Fees

This record registers and evaluates *Tiered Mechanisms for Blockchain Transaction Fees* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kiayias, A., Koutsoupias, E., Lazos, P., & Panagiotakos, G. (2024). *Tiered Mechanisms for Blockchain Transaction Fees*. Lecture notes in operations research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-031-68974-1_1).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kiayias-2024-tiered-mechanisms-blockchain",
  "type": "paper-conference",
  "title": "Tiered Mechanisms for Blockchain Transaction Fees",
  "author": [
    {
      "given": "Aggelos",
      "family": "Kiayias"
    },
    {
      "given": "Elias",
      "family": "Koutsoupias"
    },
    {
      "given": "Philip",
      "family": "Lazos"
    },
    {
      "given": "Giorgos",
      "family": "Panagiotakos"
    }
  ],
  "container-title": "Lecture notes in operations research",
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
  "URL": "https://doi.org/10.1007/978-3-031-68974-1_1",
  "DOI": "10.1007/978-3-031-68974-1_1"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-031-68974-1_1`, arXiv `2304.06014`, OpenAlex `W4404976827`). Inspected registry bibliographic record, venue classification, and citation metadata (`22` recorded citations at verification). A verified local artifact (`application/pdf`, `356306` bytes, SHA-256 `952a82a4dbea97d701b01591431dac4444d1add54b34e91fd07ca84169b358e0`) and full registry metadata snapshot (SHA-256 `aca2cfe7610c41f1073bf64c5a5e306468acdebd843a7752bc903bf646aec5a6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `16/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
