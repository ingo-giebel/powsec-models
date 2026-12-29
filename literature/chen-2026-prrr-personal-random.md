---
title: "Prrr: Personal Random Rewards for Blockchain Reporting"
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
reference_key: "chen-2026-prrr-personal-random"
---
# Prrr: Personal Random Rewards for Blockchain Reporting

This record registers and evaluates *Prrr: Personal Random Rewards for Blockchain Reporting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, H., Ke, Y., Deng, X., & Eyal, I. (2026). *Prrr: Personal Random Rewards for Blockchain Reporting*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp63933.2026.00136).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2026-prrr-personal-random",
  "type": "paper-conference",
  "title": "Prrr: Personal Random Rewards for Blockchain Reporting",
  "author": [
    {
      "given": "Hongyin",
      "family": "Chen"
    },
    {
      "given": "Yubin",
      "family": "Ke"
    },
    {
      "given": "Xiaotie",
      "family": "Deng"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp63933.2026.00136",
  "DOI": "10.1109/sp63933.2026.00136"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp63933.2026.00136`, arXiv `2511.12626`, OpenAlex `W4416357146`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1612549` bytes, SHA-256 `98ff4f49aaec6ed3be181951e3c3cfa759850f71200fef16a17bcb32f0102e18`) and full registry metadata snapshot (SHA-256 `4b43bfb03bc2a26579dde873ce8888349c43460448d59b72c7122bfcc0943767`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
