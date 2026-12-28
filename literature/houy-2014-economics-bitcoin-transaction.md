---
title: "The Economics of Bitcoin Transaction Fees"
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
reference_key: "houy-2014-economics-bitcoin-transaction"
---
# The Economics of Bitcoin Transaction Fees

This record registers and evaluates *The Economics of Bitcoin Transaction Fees* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Houy, N. (2014). *The Economics of Bitcoin Transaction Fees*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.2400519).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "houy-2014-economics-bitcoin-transaction",
  "type": "report",
  "title": "The Economics of Bitcoin Transaction Fees",
  "author": [
    {
      "given": "Nicolas",
      "family": "Houy"
    }
  ],
  "publisher": "SSRN",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.2139/ssrn.2400519",
  "DOI": "10.2139/ssrn.2400519"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.2400519`, OpenAlex `W1579912628`). Inspected registry bibliographic record, venue classification, and citation metadata (`110` recorded citations at verification). A verified local artifact (`application/pdf`, `392768` bytes, SHA-256 `a55d9828ea67013d1337fd5ee52cf3b4044932f65e65226cf4db3a26956b9445`) and full registry metadata snapshot (SHA-256 `d3063be39ccdeda536943312bbc407d731b60ca17fd0d194b81c16197ad2f040`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `15/25`, coupled-model relevance `22/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Houy (2014, SSRN 2400519) foundational microeconomic model of Bitcoin transaction-fee setting, fixed block-size caps, and strategic capacity constraints. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
