---
title: "The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "pugatsov-2026-blockchain-execution-dilemma"
---
# The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering

This record registers and evaluates *The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pugatsov, A., Ileri, C. U., & Decouchant, J. (2026). *The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering*. In *8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395* (pp. 27:1-27:26). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2026.27).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pugatsov-2026-blockchain-execution-dilemma",
  "type": "paper-conference",
  "title": "The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering",
  "author": [
    {
      "given": "Artjom",
      "family": "Pugatsov"
    },
    {
      "given": "Can Umut",
      "family": "Ileri"
    },
    {
      "given": "J\u00e9r\u00e9mie",
      "family": "Decouchant"
    }
  ],
  "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "395",
  "page": "27:1-27:26",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2026.27",
  "DOI": "10.4230/lipics.aft.2026.27"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2026.27`, arXiv `2604.23266`, OpenAlex `W7157075457`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1377718` bytes, SHA-256 `08861e7fbbed44bd87723c37cc165ec89fca8707dd7ab06f2b351700100d5d04`) and full registry metadata snapshot (SHA-256 `5feb27303f87cd71c0d2f063c96aae5016b6dc950ae41a085c16660e83e57581`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Published title (`The Execution Dilemma in Pessimistic Blockchains: Profitability XOR Fair Ordering`), publication type, conference proceedings title (`8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395`), page span (`27:1-27:26`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
