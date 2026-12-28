---
title: "Managing Write Access without Token Fees in Leaderless DAG-based Ledgers"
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
reference_key: "camargo-2023-managing-write-access"
---
# Managing Write Access without Token Fees in Leaderless DAG-based Ledgers

This record registers and evaluates *Managing Write Access without Token Fees in Leaderless DAG-based Ledgers* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Camargo, D., Vigneri, L., & Cullen, A. (2023). *Managing Write Access without Token Fees in Leaderless DAG-based Ledgers*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2307.08627).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "camargo-2023-managing-write-access",
  "type": "report",
  "title": "Managing Write Access without Token Fees in Leaderless DAG-based Ledgers",
  "author": [
    {
      "given": "Darcy",
      "family": "Camargo"
    },
    {
      "given": "Luigi",
      "family": "Vigneri"
    },
    {
      "given": "Andrew",
      "family": "Cullen"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.48550/arxiv.2307.08627",
  "DOI": "10.48550/arxiv.2307.08627"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2307.08627`, arXiv `2307.08627`, OpenAlex `W4384648473`). Inspected abstract and bibliographic scope (971 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1766256` bytes, SHA-256 `4672d8b841657b7538de4b8ca98a575c8082f9a0f81761463e5ff80f2f12b2fb`) and full registry metadata snapshot (SHA-256 `86e2c10649999621841962c6da223300103aace12ab368c46d93a6c16fc00eb8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `63/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
