---
title: "Transaction Fee Mechanism Design for the Ethereum Blockchain: An Economic Analysis of EIP-1559"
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
reference_key: "roughgarden-2020-transaction-fee-mechanism"
---
# Transaction Fee Mechanism Design for the Ethereum Blockchain: An Economic Analysis of EIP-1559

This record registers and evaluates *Transaction Fee Mechanism Design for the Ethereum Blockchain: An Economic Analysis of EIP-1559* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Roughgarden, T. (2020). *Transaction Fee Mechanism Design for the Ethereum Blockchain: An Economic Analysis of EIP-1559*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2012.00854).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "roughgarden-2020-transaction-fee-mechanism",
  "type": "report",
  "title": "Transaction Fee Mechanism Design for the Ethereum Blockchain: An Economic Analysis of EIP-1559",
  "author": [
    {
      "given": "Tim",
      "family": "Roughgarden"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2012.00854",
  "DOI": "10.48550/arxiv.2012.00854"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2012.00854`, arXiv `2012.00854`, OpenAlex `W3109883785`). Inspected abstract and bibliographic scope (312 characters of registry abstract text; `181` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `713614` bytes, SHA-256 `2ae84a48586b12377fb06033deba1905b19cb9d9ab3e53518d789fe0190d6aaf`) and full registry metadata snapshot (SHA-256 `e642a64ff322fc50bd043a1020b0a8ce2d8a46fcf3389352fadf48aaf5562463`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Roughgarden (2020) economic analysis of EIP-1559 basefee burning vs. Bitcoin first-price auctions. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
