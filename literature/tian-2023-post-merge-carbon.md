---
title: "Post-Merge Carbon Footprint Analysis and Sustainability in the NFT Art Market"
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
reference_key: "tian-2023-post-merge-carbon"
---
# Post-Merge Carbon Footprint Analysis and Sustainability in the NFT Art Market

This record registers and evaluates *Post-Merge Carbon Footprint Analysis and Sustainability in the NFT Art Market* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tian, Z. (2023). *Post-Merge Carbon Footprint Analysis and Sustainability in the NFT Art Market*. Arts. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/arts12050211).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tian-2023-post-merge-carbon",
  "type": "article-journal",
  "title": "Post-Merge Carbon Footprint Analysis and Sustainability in the NFT Art Market",
  "author": [
    {
      "given": "Zhongbo",
      "family": "Tian"
    }
  ],
  "container-title": "Arts",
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
  "URL": "https://doi.org/10.3390/arts12050211",
  "DOI": "10.3390/arts12050211"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/arts12050211`, OpenAlex `W4387055937`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `18` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8e6831561aeaceaebfb2b78fe83ef1f65fc582edf68af06474c289240c25c0fc`) are staged outside version control under gitignored `literature/downloads/metadata/tian-2023-post-merge-carbon.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
