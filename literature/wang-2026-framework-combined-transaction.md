---
title: "A Framework for Combined Transaction Posting and Pricing for Layer 2 Blockchains"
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
reference_key: "wang-2026-framework-combined-transaction"
---
# A Framework for Combined Transaction Posting and Pricing for Layer 2 Blockchains

This record registers and evaluates *A Framework for Combined Transaction Posting and Pricing for Layer 2 Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, S., Crapis, D., & Moallemi, C. C. (2026). *A Framework for Combined Transaction Posting and Pricing for Layer 2 Blockchains*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-032-07024-1_4).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2026-framework-combined-transaction",
  "type": "paper-conference",
  "title": "A Framework for Combined Transaction Posting and Pricing for Layer 2 Blockchains",
  "author": [
    {
      "given": "Shouqiao",
      "family": "Wang"
    },
    {
      "given": "Davide",
      "family": "Crapis"
    },
    {
      "given": "Ciamac C.",
      "family": "Moallemi"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-032-07024-1_4",
  "DOI": "10.1007/978-3-032-07024-1_4"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-032-07024-1_4`, arXiv `2505.19556`, OpenAlex `W7117990583`). Inspected registry bibliographic record, venue classification, and citation metadata (`2` recorded citations at verification). A verified local artifact (`application/pdf`, `732020` bytes, SHA-256 `bb7e36166c4e84314826f5fe07f7ead293c5d77121a21a9e84c5aa30990a77f0`) and full registry metadata snapshot (SHA-256 `a13a51e3edc31251afa7aa41dac858f15d1affb0f82c25d3c237c967d9ba0fe3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `12/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
