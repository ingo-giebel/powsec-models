---
title: "Transaction Fee Mechanism Design in a Post-MEV World"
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
reference_key: "bahrani-2024-transaction-fee-mechanism"
---
# Transaction Fee Mechanism Design in a Post-MEV World

This record registers and evaluates *Transaction Fee Mechanism Design in a Post-MEV World* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bahrani, M., Garimidi, P., & Roughgarden, T. (2024). *Transaction Fee Mechanism Design in a Post-MEV World*. In *6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316* (pp. 29:1-29:24). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2024.29).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bahrani-2024-transaction-fee-mechanism",
  "type": "paper-conference",
  "title": "Transaction Fee Mechanism Design in a Post-MEV World",
  "author": [
    {
      "given": "Maryam",
      "family": "Bahrani"
    },
    {
      "given": "Pranav",
      "family": "Garimidi"
    },
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "container-title": "6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "316",
  "page": "29:1-29:24",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2024.29",
  "DOI": "10.4230/lipics.aft.2024.29"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2024.29`, OpenAlex `W7223752433`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `51` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `786717` bytes, SHA-256 `8b9cbc57e58773b246dcc1320a66f4d99b162dd56b18ac72c16b6606822c31d2`) and full registry metadata snapshot (SHA-256 `ba793d70074f1a1cc0023f37a3141f4be02fa5954a97720f0e75f5acd6424d6a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`6th Conference on Advances in Financial Technologies (AFT 2024), LIPIcs, Volume 316`), page span (`29:1-29:24`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
