---
title: "A Transaction Fee Market Exists Without a Block Size Limit"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "rizun-2015-transaction-fee-market-without-limit"
---
# A Transaction Fee Market Exists Without a Block Size Limit

This record registers and evaluates *A Transaction Fee Market Exists Without a Block Size Limit* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rizun, P. R. (2015). *A Transaction Fee Market Exists Without a Block Size Limit*. Bitcoin Unlimited Fee-Market Working Paper. Retrieved December 7, 2026, from [primary source](https://www.bitcoinunlimited.info/resources/feemarket.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rizun-2015-transaction-fee-market-without-limit",
  "type": "report",
  "title": "A Transaction Fee Market Exists Without a Block Size Limit",
  "author": [
    {
      "given": "Peter R.",
      "family": "Rizun"
    }
  ],
  "container-title": "Bitcoin Unlimited Fee-Market Working Paper",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://www.bitcoinunlimited.info/resources/feemarket.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Grey Literature Specification` (canonical URL `https://www.bitcoinunlimited.info/resources/feemarket.pdf`). Inspected abstract and bibliographic scope (202 characters of registry abstract text; `120` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1372439` bytes, SHA-256 `6ca62f9e34d2044f14a4b8fb447baacece4a0f70293fef249eda274b5a56bc7a`) and full registry metadata snapshot (SHA-256 `f4d0ec0cdd617a912692ba4194e395acdda1b448e4982e169d111278261ce9e6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Orphaning-cost supply-curve argument for unconstrained block sizes; included as a historical comparator contrasted against fixed-weight consensus caps (BIP-141) and compact-block propagation efficiency. Methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
