---
title: "To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains"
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
reference_key: "wu-2026-wait-probe-arbitrage"
---
# To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains

This record registers and evaluates *To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wu, F., & Öz, B. (2026). *To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains*. In *8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395* (pp. 24:1-24:24). Schloss Dagstuhl – Leibniz-Zentrum für Informatik. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2026.24).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wu-2026-wait-probe-arbitrage",
  "type": "paper-conference",
  "title": "To Wait or To Probe: Arbitrage Competition on High-Throughput Blockchains",
  "author": [
    {
      "given": "Fei",
      "family": "Wu"
    },
    {
      "given": "Burak",
      "family": "\u00d6z"
    }
  ],
  "container-title": "8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395",
  "publisher": "Schloss Dagstuhl \u2013 Leibniz-Zentrum f\u00fcr Informatik",
  "volume": "395",
  "page": "24:1-24:24",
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
  "URL": "https://doi.org/10.4230/lipics.aft.2026.24",
  "DOI": "10.4230/lipics.aft.2026.24"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2026.24`, arXiv `2606.00720`, OpenAlex `W7163598374`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1707412` bytes, SHA-256 `40db959d76eef24409c9f3374a3d47befb7d8e546a5a030059f00348eac30e72`) and full registry metadata snapshot (SHA-256 `f2c4d90ee38b0f6a478625c242b01a18c9b441a7c99e68c6498a22fce06aaa89`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Publication type, conference proceedings title (`8th Conference on Advances in Financial Technologies (AFT 2026), LIPIcs, Volume 395`), page span (`24:1-24:24`), and publisher (`Schloss Dagstuhl – Leibniz-Zentrum für Informatik`) were reconciled on `2026-12-29` against the DataCite DOI registry.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
