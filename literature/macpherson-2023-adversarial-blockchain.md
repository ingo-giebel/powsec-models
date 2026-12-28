---
title: "Adversarial blockchain queues and trading on a CFMM"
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
reference_key: "macpherson-2023-adversarial-blockchain"
---
# Adversarial blockchain queues and trading on a CFMM

This record registers and evaluates *Adversarial blockchain queues and trading on a CFMM* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Macpherson, A. W. (2023). *Adversarial blockchain queues and trading on a CFMM*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2302.01663).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "macpherson-2023-adversarial-blockchain",
  "type": "report",
  "title": "Adversarial blockchain queues and trading on a CFMM",
  "author": [
    {
      "given": "Andrew W.",
      "family": "Macpherson"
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
  "URL": "https://doi.org/10.48550/arxiv.2302.01663",
  "DOI": "10.48550/arxiv.2302.01663"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2302.01663`, arXiv `2302.01663`, OpenAlex `W4319323533`). Inspected abstract and bibliographic scope (1035 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `272295` bytes, SHA-256 `5aa1fcbc776c48ccfafb7cc23470768c4d0783470b54c823d5457ac4e706e5cc`) and full registry metadata snapshot (SHA-256 `1acf7f87bab79dba85f5ad68fd5b99b8c40b9fdc25cf7c5c304b59d7e87e9265`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
