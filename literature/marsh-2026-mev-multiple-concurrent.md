---
title: "MEV in multiple concurrent proposer blockchains"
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
reference_key: "marsh-2026-mev-multiple-concurrent"
---
# MEV in multiple concurrent proposer blockchains

This record registers and evaluates *MEV in multiple concurrent proposer blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Marsh, B., & Landers, S. (2026). *MEV in multiple concurrent proposer blockchains*. Frontiers in Blockchain. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fbloc.2026.1782707).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "marsh-2026-mev-multiple-concurrent",
  "type": "article-journal",
  "title": "MEV in multiple concurrent proposer blockchains",
  "author": [
    {
      "given": "Benjamin",
      "family": "Marsh"
    },
    {
      "given": "Steven",
      "family": "Landers"
    }
  ],
  "container-title": "Frontiers in Blockchain",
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
  "URL": "https://doi.org/10.3389/fbloc.2026.1782707",
  "DOI": "10.3389/fbloc.2026.1782707"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fbloc.2026.1782707`, arXiv `2511.13080`, OpenAlex `W7165141778`). Inspected abstract and bibliographic scope (919 characters of registry abstract text; `6` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7cf9aa315168ffbbabf26228e8ee0a628c4f2fcd41c020fdd39a50ea830ab82b`) are staged outside version control under gitignored `literature/downloads/metadata/marsh-2026-mev-multiple-concurrent.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
