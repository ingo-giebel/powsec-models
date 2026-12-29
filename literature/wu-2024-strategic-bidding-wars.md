---
title: "Strategic Bidding Wars in On-chain Auctions"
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
reference_key: "wu-2024-strategic-bidding-wars"
---
# Strategic Bidding Wars in On-chain Auctions

This record registers and evaluates *Strategic Bidding Wars in On-chain Auctions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wu, F., Thiery, T., Leonardos, S., & Ventre, C. (2024). *Strategic Bidding Wars in On-chain Auctions*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc59979.2024.10634354).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wu-2024-strategic-bidding-wars",
  "type": "paper-conference",
  "title": "Strategic Bidding Wars in On-chain Auctions",
  "author": [
    {
      "given": "Fei",
      "family": "Wu"
    },
    {
      "given": "Thomas",
      "family": "Thiery"
    },
    {
      "given": "Stefanos",
      "family": "Leonardos"
    },
    {
      "given": "Carmine",
      "family": "Ventre"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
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
  "URL": "https://doi.org/10.1109/icbc59979.2024.10634354",
  "DOI": "10.1109/icbc59979.2024.10634354"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc59979.2024.10634354`, arXiv `2312.14510`, OpenAlex `W4401719415`). Inspected abstract and bibliographic scope (1050 characters of registry abstract text; `32` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2790953` bytes, SHA-256 `49dc173eaf84bf33eb4544bd3f1828c3aeb7279cd7ef590ef16cfbb4e95cd44d`) and full registry metadata snapshot (SHA-256 `32d77eaeb3f5ccc565b57574f3f5552960e70d584d2a61bb69c9b6968929f61a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
