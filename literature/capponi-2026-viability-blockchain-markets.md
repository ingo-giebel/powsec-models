---
title: "The Viability of Blockchain Markets under Discrete Clearing and Paid Priority"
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
reference_key: "capponi-2026-viability-blockchain-markets"
---
# The Viability of Blockchain Markets under Discrete Clearing and Paid Priority

This record registers and evaluates *The Viability of Blockchain Markets under Discrete Clearing and Paid Priority* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., Cartea, Á., & Drissi, F. (2026). *The Viability of Blockchain Markets under Discrete Clearing and Paid Priority*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2605.17425).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2026-viability-blockchain-markets",
  "type": "report",
  "title": "The Viability of Blockchain Markets under Discrete Clearing and Paid Priority",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "\u00c1lvaro",
      "family": "Cartea"
    },
    {
      "given": "Fay\u00e7al",
      "family": "Drissi"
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
  "URL": "https://doi.org/10.48550/arxiv.2605.17425",
  "DOI": "10.48550/arxiv.2605.17425"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2605.17425`, arXiv `2605.17425`, OpenAlex `W7161718588`). Inspected abstract and bibliographic scope (941 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2098911` bytes, SHA-256 `8ee2a1fe8dfc099ed03eee1fbe21d494cca6096880a61fcf0f2f2840e24aca5a`) and full registry metadata snapshot (SHA-256 `9d78acd226bb0bc7c39e26cfd19c358bbc6186fd53dfc895ec5e2e4d3e830f19`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
