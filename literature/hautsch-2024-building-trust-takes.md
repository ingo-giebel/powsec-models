---
title: "Building trust takes time: limits to arbitrage for blockchain-based assets"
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
reference_key: "hautsch-2024-building-trust-takes"
---
# Building trust takes time: limits to arbitrage for blockchain-based assets

This record registers and evaluates *Building trust takes time: limits to arbitrage for blockchain-based assets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hautsch, N., Scheuch, C., & Voigt, S. (2024). *Building trust takes time: limits to arbitrage for blockchain-based assets*. European Finance Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rof/rfae004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hautsch-2024-building-trust-takes",
  "type": "article-journal",
  "title": "Building trust takes time: limits to arbitrage for blockchain-based assets",
  "author": [
    {
      "given": "Nikolaus",
      "family": "Hautsch"
    },
    {
      "given": "Christoph",
      "family": "Scheuch"
    },
    {
      "given": "Stefan",
      "family": "Voigt"
    }
  ],
  "container-title": "European Finance Review",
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
  "URL": "https://doi.org/10.1093/rof/rfae004",
  "DOI": "10.1093/rof/rfae004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rof/rfae004`, arXiv `1812.00595`, OpenAlex `W4391899077`). Inspected abstract and bibliographic scope (812 characters of registry abstract text; `51` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `666786` bytes, SHA-256 `b6876c802de669a43201562383b1e9e748a20eb65322821867ac85d4bfb68a31`) and full registry metadata snapshot (SHA-256 `56e765e92e319cd9a74c12fb647bf2b4752a9a728de103db2b31f94bb0badc44`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
