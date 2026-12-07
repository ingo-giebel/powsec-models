---
title: "Payout Races and Congested Channels: A Formal Analysis of Security in the Lightning Network"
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
reference_key: "weintraub-2024-payout-races-congested"
---
# Payout Races and Congested Channels: A Formal Analysis of Security in the Lightning Network

This record registers and evaluates *Payout Races and Congested Channels: A Formal Analysis of Security in the Lightning Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Weintraub, B., Kumble, S. P., Nita-Rotaru, C., & Roos, S. (2024). *Payout Races and Congested Channels: A Formal Analysis of Security in the Lightning Network*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3658644.3670315).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "weintraub-2024-payout-races-congested",
  "type": "article-journal",
  "title": "Payout Races and Congested Channels: A Formal Analysis of Security in the Lightning Network",
  "author": [
    {
      "given": "Ben",
      "family": "Weintraub"
    },
    {
      "given": "Satwik Prabhu",
      "family": "Kumble"
    },
    {
      "given": "Cristina",
      "family": "Nita-Rotaru"
    },
    {
      "given": "Stefanie",
      "family": "Roos"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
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
  "URL": "https://doi.org/10.1145/3658644.3670315",
  "DOI": "10.1145/3658644.3670315"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3658644.3670315`, arXiv `2405.02147`, OpenAlex `W4405181153`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `72264d3368f51099e0460e95abdeb84d2fd93a73cc1fcc68540af3da7f1d2519`) are staged outside version control under gitignored `literature/downloads/metadata/weintraub-2024-payout-races-congested.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
