---
title: "Strategic Bidding Incentives in Ethereum Block Building Auctions"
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
reference_key: "wu-2026-strategic-bidding-incentives"
---
# Strategic Bidding Incentives in Ethereum Block Building Auctions

This record registers and evaluates *Strategic Bidding Incentives in Ethereum Block Building Auctions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wu, F., Thiery, T., Leonardos, S., & Ventre, C. (2026). *Strategic Bidding Incentives in Ethereum Block Building Auctions*. Distributed Ledger Technologies Research and Practice. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3833393).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wu-2026-strategic-bidding-incentives",
  "type": "article-journal",
  "title": "Strategic Bidding Incentives in Ethereum Block Building Auctions",
  "author": [
    {
      "given": "Fei",
      "family": "Wu"
    },
    {
      "given": "Thomas",
      "family": "Thiery"
    },
    {
      "given": "Stefanos",
      "family": "Leonardos"
    },
    {
      "given": "Carmine",
      "family": "Ventre"
    }
  ],
  "container-title": "Distributed Ledger Technologies Research and Practice",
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
  "URL": "https://doi.org/10.1145/3833393",
  "DOI": "10.1145/3833393"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3833393`, OpenAlex `W7170194653`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2186456` bytes, SHA-256 `59bf5bf5512db0c678c3922dc1499661ad5ffe7fbae9661dd710b6b6a426a844`) and full registry metadata snapshot (SHA-256 `10c889dd5e12a5aed73e712d2e538d7b7f3ddae976fe708416ea1084fa9f8358`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
