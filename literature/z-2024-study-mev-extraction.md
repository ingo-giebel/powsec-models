---
title: "A Study of MEV Extraction Techniques on a First-Come-First-Served Blockchain"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "z-2024-study-mev-extraction"
---
# A Study of MEV Extraction Techniques on a First-Come-First-Served Blockchain

This record registers and evaluates *A Study of MEV Extraction Techniques on a First-Come-First-Served Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Öz, B., Rezabek, F., Gebele, J., Hoops, F., & Matthes, F. (2024). *A Study of MEV Extraction Techniques on a First-Come-First-Served Blockchain*. ACM Symposium on Applied Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3605098.3635990).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "z-2024-study-mev-extraction",
  "type": "paper-conference",
  "title": "A Study of MEV Extraction Techniques on a First-Come-First-Served Blockchain",
  "author": [
    {
      "given": "Burak",
      "family": "\u00d6z"
    },
    {
      "given": "Filip",
      "family": "Rezabek"
    },
    {
      "given": "Jonas",
      "family": "Gebele"
    },
    {
      "given": "Felix",
      "family": "Hoops"
    },
    {
      "given": "Florian",
      "family": "Matthes"
    }
  ],
  "container-title": "ACM Symposium on Applied Computing",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1145/3605098.3635990",
  "DOI": "10.1145/3605098.3635990"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3605098.3635990`, arXiv `2308.06513`, OpenAlex `W4398169031`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `19` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `716806` bytes, SHA-256 `7df93ded998ae2620b3ca2045cfdfd139d2704df6caf847239448e9db2d86b8b`) and full registry metadata snapshot (SHA-256 `142c2ed37c660f5271ed778bc9dd2796ded276cee55b085b11846081e0b0a871`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
