---
title: "Multidimensional Blockchain Fees Are (Essentially) Optimal"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "angeris-2024-multidimensional-blockchain"
---
# Multidimensional Blockchain Fees Are (Essentially) Optimal

This record registers and evaluates *Multidimensional Blockchain Fees Are (Essentially) Optimal* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Angeris, G., Diamandis, T., & Moallemi, C. C. (2025). *Multidimensional Blockchain Fees Are (Essentially) Optimal*. LIPIcs, Volume 354, AFT 2025, 24:1-24:23. Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/lipics.aft.2025.24).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "angeris-2024-multidimensional-blockchain",
  "type": "paper-conference",
  "title": "Multidimensional Blockchain Fees Are (Essentially) Optimal",
  "author": [
    {
      "given": "Guillermo",
      "family": "Angeris"
    },
    {
      "given": "Theo",
      "family": "Diamandis"
    },
    {
      "given": "Ciamac C.",
      "family": "Moallemi"
    }
  ],
  "container-title": "LIPIcs, Volume 354, AFT 2025",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.4230/lipics.aft.2025.24",
  "DOI": "10.4230/lipics.aft.2025.24",
  "page": "24:1-24:23"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.4230/lipics.aft.2025.24`, arXiv `2402.08661`, OpenAlex `W7110189452`). Inspected abstract and bibliographic scope (1139 characters of registry abstract text; `19` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `763129` bytes, SHA-256 `95ae7373cc49383d0437f6ad0a1e3bce98412790e3abf7ab51666ea78a2aa1c2`) and full registry metadata snapshot (SHA-256 `51a91a04cbe8ddb5e3e47cc74fe638e3590f39d0986386c25431daf2b7c59bcc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
