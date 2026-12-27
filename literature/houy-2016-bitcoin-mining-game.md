---
title: "The Bitcoin Mining Game"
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
reference_key: "houy-2016-bitcoin-mining-game"
---
# The Bitcoin Mining Game

This record registers and evaluates *The Bitcoin Mining Game* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Houy, N. (2016). *The Bitcoin Mining Game*. Ledger. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5195/ledger.2016.13).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "houy-2016-bitcoin-mining-game",
  "type": "article-journal",
  "title": "The Bitcoin Mining Game",
  "author": [
    {
      "given": "Nicolas",
      "family": "Houy"
    }
  ],
  "container-title": "Ledger",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.5195/ledger.2016.13",
  "DOI": "10.5195/ledger.2016.13"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5195/ledger.2016.13`, OpenAlex `W3123528008`). Inspected abstract and bibliographic scope (713 characters of registry abstract text; `102` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `acf21b2a873a4abc262c076bbefd533d8c7c8cb25fa4868a8c50c506a333f256`) are staged outside version control under gitignored `literature/downloads/metadata/houy-2016-bitcoin-mining-game.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Houy (2016) economic rationale of block-size limits and transaction-fee equilibrium. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
