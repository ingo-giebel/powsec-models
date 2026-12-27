---
title: "Transaction Fees, Block Size Limit, and Auctions in Bitcoin"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "dimitri-2019-transaction-fees-block"
---
# Transaction Fees, Block Size Limit, and Auctions in Bitcoin

This record registers and evaluates *Transaction Fees, Block Size Limit, and Auctions in Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dimitri, N. (2019). *Transaction Fees, Block Size Limit, and Auctions in Bitcoin*. Ledger. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5195/ledger.2019.145).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "dimitri-2019-transaction-fees-block",
  "type": "article-journal",
  "title": "Transaction Fees, Block Size Limit, and Auctions in Bitcoin",
  "author": [
    {
      "given": "Nicola",
      "family": "Dimitri"
    }
  ],
  "container-title": "Ledger",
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
  "URL": "https://doi.org/10.5195/ledger.2019.145",
  "DOI": "10.5195/ledger.2019.145"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5195/ledger.2019.145`, OpenAlex `W2948297784`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `23` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `972415` bytes, SHA-256 `9c051cb39d905bce0d5b9dc99e7f4eb119c670b5ec58ba96cdd1f720187eac71`) and full registry metadata snapshot (SHA-256 `531e4d4658e7fa3c9cc84be91338a7141d92a5dd56e33a3127fdd818b08207dd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Dimitri (2019) Ledger game-theoretic transaction-fee equilibrium in Bitcoin. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
