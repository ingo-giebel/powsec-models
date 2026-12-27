---
title: "Effect of Bitcoin fee on transaction-confirmation process"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "kasahara-2016-effect-bitcoin-fee"
---
# Effect of Bitcoin fee on transaction-confirmation process

This record registers and evaluates *Effect of Bitcoin fee on transaction-confirmation process* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kasahara, S., & Kawahara, J. (2019). *Effect of Bitcoin fee on transaction-confirmation process*. Journal of Industrial & Management Optimization, *15*(1), 365-386. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1604.00103), DOI [10.3934/jimo.2018047](https://doi.org/10.3934/jimo.2018047).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kasahara-2016-effect-bitcoin-fee",
  "type": "article-journal",
  "title": "Effect of Bitcoin fee on transaction-confirmation process",
  "author": [
    {
      "given": "Shoji",
      "family": "Kasahara"
    },
    {
      "given": "Jun",
      "family": "Kawahara"
    }
  ],
  "container-title": "Journal of Industrial & Management Optimization",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://arxiv.org/abs/1604.00103",
  "DOI": "10.3934/jimo.2018047",
  "volume": "15",
  "issue": "1",
  "page": "365-386"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.3934/jimo.2018047`, arXiv `1604.00103`). Inspected abstract and bibliographic scope (835 characters of registry abstract text; `140` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `448559` bytes, SHA-256 `f478678a0d9b8e4613c75ab479d41bd3732e8e6b8cba8c1c0b9a41f6d6c10fe0`) and full registry metadata snapshot (SHA-256 `11a1af6a3676abaf4c85b5539ad5a639c1fc099c315ec65d3b2a7246c6d92965`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Kasahara & Kawahara (2016) M/G/1 priority-queue waiting-time law for Bitcoin fee-tiered confirmation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
