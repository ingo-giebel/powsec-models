---
title: "Auctioning Time to Mitigate Latency Races: Theory and Evidence from Blockchains"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "capponi-2026-auctioning-time-mitigate"
---
# Auctioning Time to Mitigate Latency Races: Theory and Evidence from Blockchains

This record registers and evaluates *Auctioning Time to Mitigate Latency Races: Theory and Evidence from Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., & Zhu, B. (2026). *Auctioning Time to Mitigate Latency Races: Theory and Evidence from Blockchains*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.6240079).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2026-auctioning-time-mitigate",
  "type": "report",
  "title": "Auctioning Time to Mitigate Latency Races: Theory and Evidence from Blockchains",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Brian",
      "family": "Zhu"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.6240079",
  "DOI": "10.2139/ssrn.6240079"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.6240079`, arXiv `2512.10094`, OpenAlex `W7134925649`). Inspected registry bibliographic record, venue classification, and citation metadata (`4` recorded citations at verification). A verified local artifact (`application/pdf`, `750093` bytes, SHA-256 `e967dad520bcc9bd70a5aa4a457f3b13ca9f8ee7815c2459b01c7e9e5702af8a`) and full registry metadata snapshot (SHA-256 `2df4e671ef523eb6b360545589e33b236fe11edf7a099bb9f262894f4b4926cc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
