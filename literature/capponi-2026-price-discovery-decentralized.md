---
title: "Price Discovery on Decentralized Exchanges"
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
reference_key: "capponi-2026-price-discovery-decentralized"
---
# Price Discovery on Decentralized Exchanges

This record registers and evaluates *Price Discovery on Decentralized Exchanges* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., Jia, R., & Yu, S. (2026). *Price Discovery on Decentralized Exchanges*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhag002).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2026-price-discovery-decentralized",
  "type": "article-journal",
  "title": "Price Discovery on Decentralized Exchanges",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Ruizhe",
      "family": "Jia"
    },
    {
      "given": "Shihao",
      "family": "Yu"
    }
  ],
  "container-title": "Review of Financial Studies",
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
  "URL": "https://doi.org/10.1093/rfs/hhag002",
  "DOI": "10.1093/rfs/hhag002"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhag002`, OpenAlex `W7124970252`). Inspected abstract and bibliographic scope (622 characters of registry abstract text; `31` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `31a17fa6e6799a054fc459838d4976f33d4ca7051b4e0cf33cae4917b22326c4`) are staged outside version control under gitignored `literature/downloads/metadata/capponi-2026-price-discovery-decentralized.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
