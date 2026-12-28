---
title: "Open vs. Sealed: Auction Format Choice for Maximal Extractable Value"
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
reference_key: "adadurov-2026-open-sealed-auction"
---
# Open vs. Sealed: Auction Format Choice for Maximal Extractable Value

This record registers and evaluates *Open vs. Sealed: Auction Format Choice for Maximal Extractable Value* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Adadurov, A., Barseghyan, S., Chtepine, A., Eloranta, A., Sebyakin, A., & Valitov, A. (2026). *Open vs. Sealed: Auction Format Choice for Maximal Extractable Value*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2603.16333).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "adadurov-2026-open-sealed-auction",
  "type": "report",
  "title": "Open vs. Sealed: Auction Format Choice for Maximal Extractable Value",
  "author": [
    {
      "given": "Aleksei",
      "family": "Adadurov"
    },
    {
      "given": "S.",
      "family": "Barseghyan"
    },
    {
      "given": "Anton",
      "family": "Chtepine"
    },
    {
      "given": "Antero",
      "family": "Eloranta"
    },
    {
      "given": "Andrei",
      "family": "Sebyakin"
    },
    {
      "given": "Arsenii",
      "family": "Valitov"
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
  "URL": "https://doi.org/10.48550/arxiv.2603.16333",
  "DOI": "10.48550/arxiv.2603.16333"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2603.16333`, arXiv `2603.16333`, OpenAlex `W7138894207`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1377366` bytes, SHA-256 `29b154d79d91a32813172d6be9490c9dd158fedb5475bdd4ca1e64d96f712611`) and full registry metadata snapshot (SHA-256 `d880594c51b9113f1e45655cd074a122f016388e4faf8742fff21ca0a3ee1b3b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
