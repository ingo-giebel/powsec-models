---
title: "STARVESPAM: Mitigating Spam with Local Reputation in Permissionless Blockchains"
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
reference_key: "chotkan-2025-starvespam-mitigating-spam"
---
# STARVESPAM: Mitigating Spam with Local Reputation in Permissionless Blockchains

This record registers and evaluates *STARVESPAM: Mitigating Spam with Local Reputation in Permissionless Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chotkan, R., Nasrulin, B., Decouchant, J., & Pouwelse, J. A. (2025). *STARVESPAM: Mitigating Spam with Local Reputation in Permissionless Blockchains*. Conference on Blockchain Research & Applications for Innovative Networks and Services (BRAINS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/brains67003.2025.11302925).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chotkan-2025-starvespam-mitigating-spam",
  "type": "paper-conference",
  "title": "STARVESPAM: Mitigating Spam with Local Reputation in Permissionless Blockchains",
  "author": [
    {
      "given": "Rowdy",
      "family": "Chotkan"
    },
    {
      "given": "Bulat",
      "family": "Nasrulin"
    },
    {
      "given": "J\u00e9r\u00e9mie",
      "family": "Decouchant"
    },
    {
      "given": "Johan A.",
      "family": "Pouwelse"
    }
  ],
  "container-title": "Conference on Blockchain Research & Applications for Innovative Networks and Services (BRAINS)",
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
  "URL": "https://doi.org/10.1109/brains67003.2025.11302925",
  "DOI": "10.1109/brains67003.2025.11302925"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/brains67003.2025.11302925`, arXiv `2509.23427`, OpenAlex `W7117109182`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `444148` bytes, SHA-256 `df2f6667d53e3bd868da16246e117642fce29b8fb31e4f79162276b9c7f221d1`) and full registry metadata snapshot (SHA-256 `e119e4c92378944cf42873a8574823f69e730a1622d503a03ff2d7215f6965fb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
