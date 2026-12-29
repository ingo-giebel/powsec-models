---
title: "Towards Decentralized Searcher Competition in MEV Markets"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sarenche-2026-towards-decentralized-mev"
---
# Towards Decentralized Searcher Competition in MEV Markets

This record registers and evaluates *Towards Decentralized Searcher Competition in MEV Markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sarenche, R., & Liu, Y. (2026). *Towards Decentralized Searcher Competition in MEV Markets*. In *8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395* (pp. 21:1-21:24). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2026.21).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sarenche-2026-towards-decentralized-mev",
  "type": "paper-conference",
  "title": "Towards Decentralized Searcher Competition in MEV Markets",
  "author": [
    {
      "given": "Roozbeh",
      "family": "Sarenche"
    },
    {
      "given": "Yunwen",
      "family": "Liu"
    }
  ],
  "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "395",
  "page": "21:1-21:24",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2026.21",
  "DOI": "10.4230/lipics.aft.2026.21"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2026.21`, arXiv `2608.05011`, OpenAlex `W7196950282`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1198798` bytes, SHA-256 `da99e61b24e8a97b125310c954fb51f30fa4de3f710b3547b4946fb2fc740d75`) and full registry metadata snapshot (SHA-256 `f0a52cd25ade4dd5ff2eac48b9ace01679489418fccf7524b99bc26b55f543b0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395`), page span (`21:1-21:24`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
