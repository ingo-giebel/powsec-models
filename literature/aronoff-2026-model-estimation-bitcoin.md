---
title: "A Model and Estimation of the Bitcoin Transaction Fee"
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
reference_key: "aronoff-2026-model-estimation-bitcoin"
---
# A Model and Estimation of the Bitcoin Transaction Fee

This record registers and evaluates *A Model and Estimation of the Bitcoin Transaction Fee* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aronoff, D., Praizner, K., & Sabouri, A. (2026). *A Model and Estimation of the Bitcoin Transaction Fee*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2604.17183).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aronoff-2026-model-estimation-bitcoin",
  "type": "report",
  "title": "A Model and Estimation of the Bitcoin Transaction Fee",
  "author": [
    {
      "given": "Daniel",
      "family": "Aronoff"
    },
    {
      "given": "Kristian",
      "family": "Praizner"
    },
    {
      "given": "Armin",
      "family": "Sabouri"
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
  "URL": "https://doi.org/10.48550/arxiv.2604.17183",
  "DOI": "10.48550/arxiv.2604.17183"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2604.17183`, arXiv `2604.17183`, OpenAlex `W7155087783`). Inspected abstract and bibliographic scope (1170 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2780385` bytes, SHA-256 `41c8487779b5cf38ab38f078e17550eb10eff67227abbb2480e22b35d5a345fc`) and full registry metadata snapshot (SHA-256 `352624a03d1459863d24ea5e8d84ed2343d83170114d94f1653321dca8959ead`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `24/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
