---
title: "Blockchain transaction fee and Ethereum Merge"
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
reference_key: "jain-2023-blockchain-transaction-fee"
---
# Blockchain transaction fee and Ethereum Merge

This record registers and evaluates *Blockchain transaction fee and Ethereum Merge* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jain, A., Jain, C., & Krystyniak, K. (2023). *Blockchain transaction fee and Ethereum Merge*. Finance research letters. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.frl.2023.104507).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jain-2023-blockchain-transaction-fee",
  "type": "article-journal",
  "title": "Blockchain transaction fee and Ethereum Merge",
  "author": [
    {
      "given": "Archana",
      "family": "Jain"
    },
    {
      "given": "Chinmay",
      "family": "Jain"
    },
    {
      "given": "Karolina",
      "family": "Krystyniak"
    }
  ],
  "container-title": "Finance research letters",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1016/j.frl.2023.104507",
  "DOI": "10.1016/j.frl.2023.104507"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.frl.2023.104507`, OpenAlex `W4387122242`). Inspected abstract and bibliographic scope (636 characters of registry abstract text; `31` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `029f93455de5b8de84b0d836b0015b719793e620c42714741dcd3aa2e72a897d`) are staged outside version control under gitignored `literature/downloads/metadata/jain-2023-blockchain-transaction-fee.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
