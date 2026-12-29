---
title: "Transaction Fee Mechanism Design with Active Block Producers"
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
reference_key: "bahrani-2024-transaction-fee-mechanism-2"
---
# Transaction Fee Mechanism Design with Active Block Producers

This record registers and evaluates *Transaction Fee Mechanism Design with Active Block Producers* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bahrani, M., Garimidi, P., & Roughgarden, T. (2024). *Transaction Fee Mechanism Design with Active Block Producers*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-031-69231-4_6).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bahrani-2024-transaction-fee-mechanism-2",
  "type": "paper-conference",
  "title": "Transaction Fee Mechanism Design with Active Block Producers",
  "author": [
    {
      "given": "Maryam",
      "family": "Bahrani"
    },
    {
      "given": "Pranav",
      "family": "Garimidi"
    },
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-031-69231-4_6",
  "DOI": "10.1007/978-3-031-69231-4_6"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-031-69231-4_6`, arXiv `2307.01686`, OpenAlex `W4404863621`). Inspected registry bibliographic record, venue classification, and citation metadata (`30` recorded citations at verification). A verified local artifact (`application/pdf`, `283512` bytes, SHA-256 `6f95b14467e05dff64c446aa15698ae8815a501c3f9ab4a09813e3b24ae36b69`) and full registry metadata snapshot (SHA-256 `20d6f10af9072375f1928e18f27469a714be094fbb81f6910452bea12de295d6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
