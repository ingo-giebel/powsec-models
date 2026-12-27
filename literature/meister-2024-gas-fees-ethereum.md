---
title: "Gas fees on the Ethereum blockchain: from foundations to derivative valuations"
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
reference_key: "meister-2024-gas-fees-ethereum"
---
# Gas fees on the Ethereum blockchain: from foundations to derivative valuations

This record registers and evaluates *Gas fees on the Ethereum blockchain: from foundations to derivative valuations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Meister, B. K., & Price, H. C. W. (2024). *Gas fees on the Ethereum blockchain: from foundations to derivative valuations*. Frontiers in Blockchain. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fbloc.2024.1462666).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "meister-2024-gas-fees-ethereum",
  "type": "article-journal",
  "title": "Gas fees on the Ethereum blockchain: from foundations to derivative valuations",
  "author": [
    {
      "given": "Bernhard K.",
      "family": "Meister"
    },
    {
      "given": "Henry C. W.",
      "family": "Price"
    }
  ],
  "container-title": "Frontiers in Blockchain",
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
  "URL": "https://doi.org/10.3389/fbloc.2024.1462666",
  "DOI": "10.3389/fbloc.2024.1462666"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fbloc.2024.1462666`, arXiv `2406.06524`, OpenAlex `W4404340242`). Inspected abstract and bibliographic scope (1094 characters of registry abstract text; `27` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1f46d37d95be5ac6a1b1840aab38b1c055e15ab8d92712649c1d78848fc8d396`) are staged outside version control under gitignored `literature/downloads/metadata/meister-2024-gas-fees-ethereum.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
