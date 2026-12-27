---
title: "Blockchain software patterns for the design of decentralized applications: A systematic literature review"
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
reference_key: "six-2022-blockchain-software-patterns"
---
# Blockchain software patterns for the design of decentralized applications: A systematic literature review

This record registers and evaluates *Blockchain software patterns for the design of decentralized applications: A systematic literature review* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Six, N., Herbaut, N., & Salinesi, C. (2022). *Blockchain software patterns for the design of decentralized applications: A systematic literature review*. Blockchain Research and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.bcra.2022.100061).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "six-2022-blockchain-software-patterns",
  "type": "article-journal",
  "title": "Blockchain software patterns for the design of decentralized applications: A systematic literature review",
  "author": [
    {
      "given": "Nicolas",
      "family": "Six"
    },
    {
      "given": "Nicolas",
      "family": "Herbaut"
    },
    {
      "given": "Camille",
      "family": "Salinesi"
    }
  ],
  "container-title": "Blockchain Research and Applications",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1016/j.bcra.2022.100061",
  "DOI": "10.1016/j.bcra.2022.100061"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.bcra.2022.100061`, arXiv `2201.04374`, OpenAlex `W4206017375`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `94` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `24e3ea493cbf9f52496764326a6970189c445e081985d33e13c1f763e06f53d7`) are staged outside version control under gitignored `literature/downloads/metadata/six-2022-blockchain-software-patterns.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
