---
title: "Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand"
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
reference_key: "solmaz-2025-optimistic-mev-ethereum"
---
# Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand

This record registers and evaluates *Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Solmaz, O., Heimbach, L., Vonlanthen, Y., & Wattenhofer, R. P. (2025). *Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand*. In *7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354* (pp. 28:1-28:24). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2025.28).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "solmaz-2025-optimistic-mev-ethereum",
  "type": "paper-conference",
  "title": "Optimistic MEV in Ethereum Layer 2s: Why Blockspace Is Always in Demand",
  "author": [
    {
      "given": "Ozan",
      "family": "Solmaz"
    },
    {
      "given": "Lioba",
      "family": "Heimbach"
    },
    {
      "given": "Yann",
      "family": "Vonlanthen"
    },
    {
      "given": "Roger P.",
      "family": "Wattenhofer"
    }
  ],
  "container-title": "7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "354",
  "page": "28:1-28:24",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.4230/lipics.aft.2025.28",
  "DOI": "10.4230/lipics.aft.2025.28"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2025.28`, arXiv `2506.14768`, OpenAlex `W7109997224`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `16` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1556174` bytes, SHA-256 `6a47a7c62c387409c54e398d6110991ffda4231d9a33a2a8cd3344051206ac88`) and full registry metadata snapshot (SHA-256 `176dfe6358c5e5af4177e1980450d9bd6a099797d91b7d1b58a39c92f85548c7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`7th Conference on Advances in Financial Technologies (AFT 2025), LIPIcs, Volume 354`), page span (`28:1-28:24`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
