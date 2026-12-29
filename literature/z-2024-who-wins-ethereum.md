---
title: "Who Wins Ethereum Block Building Auctions and Why?"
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
reference_key: "z-2024-who-wins-ethereum"
---
# Who Wins Ethereum Block Building Auctions and Why?

This record registers and evaluates *Who Wins Ethereum Block Building Auctions and Why?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Öz, B., Sui, D., Thiery, T., & Matthes, F. (2024). *Who Wins Ethereum Block Building Auctions and Why?*. In *6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316* (pp. 22:1-22:25). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2024.22).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "z-2024-who-wins-ethereum",
  "type": "paper-conference",
  "title": "Who Wins Ethereum Block Building Auctions and Why?",
  "author": [
    {
      "given": "Burak",
      "family": "\u00d6z"
    },
    {
      "given": "Danning",
      "family": "Sui"
    },
    {
      "given": "Thomas",
      "family": "Thiery"
    },
    {
      "given": "Florian",
      "family": "Matthes"
    }
  ],
  "container-title": "6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "316",
  "page": "22:1-22:25",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2024.22",
  "DOI": "10.4230/lipics.aft.2024.22"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2024.22`, arXiv `2407.13931`, OpenAlex `W4402855381`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `59` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1289758` bytes, SHA-256 `33e56440afb06b97c7e6097d7433a9b6d8ea1ae741b7b92533503c875b20c868`) and full registry metadata snapshot (SHA-256 `4c9a69f3452efd74f29d75b9e6a9ec69c4fb5bdab979e06b7741db3df8849c61`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316`), page span (`22:1-22:25`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
