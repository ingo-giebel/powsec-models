---
title: "Solutions to Scalability of Blockchain: A Survey"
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
reference_key: "zhou-2020-solutions-scalability-blockchain"
---
# Solutions to Scalability of Blockchain: A Survey

This record registers and evaluates *Solutions to Scalability of Blockchain: A Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhou, Q., Huang, H., Zheng, Z., & Bian, J. (2020). *Solutions to Scalability of Blockchain: A Survey*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2020.2967218).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhou-2020-solutions-scalability-blockchain",
  "type": "article-journal",
  "title": "Solutions to Scalability of Blockchain: A Survey",
  "author": [
    {
      "given": "Qiheng",
      "family": "Zhou"
    },
    {
      "given": "Huawei",
      "family": "Huang"
    },
    {
      "given": "Zibin",
      "family": "Zheng"
    },
    {
      "given": "Jing",
      "family": "Bian"
    }
  ],
  "container-title": "IEEE Access",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1109/access.2020.2967218",
  "DOI": "10.1109/access.2020.2967218"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2020.2967218`, OpenAlex `W3000385461`). Inspected abstract and bibliographic scope (706 characters of registry abstract text; `876` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5560856` bytes, SHA-256 `8324e15dca5af0adc7c0b1dfaad07862444a74ff5f9c0724e6ce67520901a535`) and full registry metadata snapshot (SHA-256 `6f7543d63d7a3fb8cbd6ee8185bb56d9da8f26205ff257e2e73271cbf3659dbe`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
