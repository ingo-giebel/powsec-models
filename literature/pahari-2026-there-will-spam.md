---
title: "There Will Be Spam: Characterizing State-Invariant Transactions and Speculative MEV"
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
reference_key: "pahari-2026-there-will-spam"
---
# There Will Be Spam: Characterizing State-Invariant Transactions and Speculative MEV

This record registers and evaluates *There Will Be Spam: Characterizing State-Invariant Transactions and Speculative MEV* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pahari, V., Messias, J., & Torres, C. F. (2026). *There Will Be Spam: Characterizing State-Invariant Transactions and Speculative MEV*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2607.24172).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pahari-2026-there-will-spam",
  "type": "report",
  "title": "There Will Be Spam: Characterizing State-Invariant Transactions and Speculative MEV",
  "author": [
    {
      "given": "Vabuk",
      "family": "Pahari"
    },
    {
      "given": "Johnnatan",
      "family": "Messias"
    },
    {
      "given": "Christof Ferreira",
      "family": "Torres"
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
  "URL": "https://doi.org/10.48550/arxiv.2607.24172",
  "DOI": "10.48550/arxiv.2607.24172"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2607.24172`, arXiv `2607.24172`, OpenAlex `W7171501066`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1119547` bytes, SHA-256 `79f62ff4542e784ae4d7880ca796e30f8dbc5edfb6597431d4a5f86afb3a10d5`) and full registry metadata snapshot (SHA-256 `62e6d417154c7d7dc76c8d818afc2983c9b96f49bbc7c49481b1b5a9f7387e9b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
