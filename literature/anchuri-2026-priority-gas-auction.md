---
title: "Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "anchuri-2026-priority-gas-auction"
---
# Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base

This record registers and evaluates *Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Anchuri, P., Felten, E. W., & Mamageishvili, A. (2026). *Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2610.03922).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "anchuri-2026-priority-gas-auction",
  "type": "report",
  "title": "Priority Gas Auction Cadence and Searcher Competition: Evidence from Flashblocks on Base",
  "author": [
    {
      "given": "Pranay",
      "family": "Anchuri"
    },
    {
      "given": "Edward W.",
      "family": "Felten"
    },
    {
      "given": "Akaki",
      "family": "Mamageishvili"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2610.03922",
  "DOI": "10.48550/arxiv.2610.03922"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2610.03922`, arXiv `2610.03922`, OpenAlex `W7220668117`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `498251` bytes, SHA-256 `f050eaf6e9e7e8719d5a9c52a8c29b68f00da005a7fc636235f06cec90a9a2c5`) and full registry metadata snapshot (SHA-256 `fa691d48540470f807392ce85873421f783a6e8b968346bb7126fba5e56abfcf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
