---
title: "Determining Blockchain Transaction Timing and Fee with Observable Mempools"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bai-2025-determining-blockchain-timing"
---
# Determining Blockchain Transaction Timing and Fee with Observable Mempools

This record registers and evaluates *Determining Blockchain Transaction Timing and Fee with Observable Mempools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bai, Q., Xu, Y., Zhou, Z., & Wang, X. (2025). *Determining Blockchain Transaction Timing and Fee with Observable Mempools*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2512.21923), DOI [10.48550/arxiv.2512.21923](https://doi.org/10.48550/arxiv.2512.21923).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bai-2025-determining-blockchain-timing",
  "type": "report",
  "title": "Determining Blockchain Transaction Timing and Fee with Observable Mempools",
  "author": [
    {
      "given": "Qianlan",
      "family": "Bai"
    },
    {
      "given": "Yuedong",
      "family": "Xu"
    },
    {
      "given": "Zhijian",
      "family": "Zhou"
    },
    {
      "given": "Xin",
      "family": "Wang"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2512.21923",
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
  "URL": "https://arxiv.org/abs/2512.21923",
  "DOI": "10.48550/arxiv.2512.21923"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2512.21923`, arXiv `2512.21923`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `874870` bytes, SHA-256 `1b3328ec79ecf549ea9d7b3b963a7f0220e61cebfbfe16fb9a073cb24f079a9e`) and full registry metadata snapshot (SHA-256 `db33cee67b2789f65069b6becbeecb3a5cf255c2659d25dc9ec397ecd78cc4e9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
