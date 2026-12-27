---
title: "Performance Analysis of Blockchain Consensus System With Interference Factors and Sleep Stage"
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
reference_key: "ma-2020-performance-analysis-blockchain"
---
# Performance Analysis of Blockchain Consensus System With Interference Factors and Sleep Stage

This record registers and evaluates *Performance Analysis of Blockchain Consensus System With Interference Factors and Sleep Stage* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ma, Z., Fan, J., Zhang, Y., & Liu, L. (2020). *Performance Analysis of Blockchain Consensus System With Interference Factors and Sleep Stage*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2020.3005919).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ma-2020-performance-analysis-blockchain",
  "type": "article-journal",
  "title": "Performance Analysis of Blockchain Consensus System With Interference Factors and Sleep Stage",
  "author": [
    {
      "given": "Zhanyou",
      "family": "Ma"
    },
    {
      "given": "Jiaqi",
      "family": "Fan"
    },
    {
      "given": "Yang",
      "family": "Zhang"
    },
    {
      "given": "Lin",
      "family": "Liu"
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
  "URL": "https://doi.org/10.1109/access.2020.3005919",
  "DOI": "10.1109/access.2020.3005919"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2020.3005919`, OpenAlex `W3040236788`). Inspected abstract and bibliographic scope (1101 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1123718` bytes, SHA-256 `dbb71ab132e1d85116058ff8004e73a6882a9ad211e979f8384d44d64bf7cfe1`) and full registry metadata snapshot (SHA-256 `eb8e147c6ed4e2ce409e62fd5e20e7603ad04584d79e46801ddb8239cd5eebc4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
