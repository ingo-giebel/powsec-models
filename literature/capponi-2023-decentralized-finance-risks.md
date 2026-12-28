---
title: "Decentralized Finance: Protocols, Risks, and Governance"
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
reference_key: "capponi-2023-decentralized-finance-risks"
---
# Decentralized Finance: Protocols, Risks, and Governance

This record registers and evaluates *Decentralized Finance: Protocols, Risks, and Governance* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., Iyengar, G., & Sethuraman, J. (2023). *Decentralized Finance: Protocols, Risks, and Governance*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2312.01018).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2023-decentralized-finance-risks",
  "type": "report",
  "title": "Decentralized Finance: Protocols, Risks, and Governance",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Garud",
      "family": "Iyengar"
    },
    {
      "given": "Jay",
      "family": "Sethuraman"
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
  "URL": "https://doi.org/10.48550/arxiv.2312.01018",
  "DOI": "10.48550/arxiv.2312.01018"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2312.01018`, arXiv `2312.01018`, OpenAlex `W4389363325`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `698221` bytes, SHA-256 `7e36c9ac314821204a838e55045a3332bc56aa2d4f7538a9437e5f36a1cdd312`) and full registry metadata snapshot (SHA-256 `1ec3d7bda47bc7241610440c103c362cf736fa582911b027511e159b00f922b4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
