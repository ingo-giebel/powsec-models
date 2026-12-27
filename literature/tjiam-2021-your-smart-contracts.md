---
title: "Your Smart Contracts Are Not Secure: Investigating Arbitrageurs and Oracle Manipulators in Ethereum"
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
reference_key: "tjiam-2021-your-smart-contracts"
---
# Your Smart Contracts Are Not Secure: Investigating Arbitrageurs and Oracle Manipulators in Ethereum

This record registers and evaluates *Your Smart Contracts Are Not Secure: Investigating Arbitrageurs and Oracle Manipulators in Ethereum* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tjiam, K., Wang, R., Chen, H., & Liang, K. (2021). *Your Smart Contracts Are Not Secure: Investigating Arbitrageurs and Oracle Manipulators in Ethereum*. Proceedings of the 3rd Workshop on Cyber-Security Arms Race. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3474374.3486916).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tjiam-2021-your-smart-contracts",
  "type": "paper-conference",
  "title": "Your Smart Contracts Are Not Secure: Investigating Arbitrageurs and Oracle Manipulators in Ethereum",
  "author": [
    {
      "given": "Kevin",
      "family": "Tjiam"
    },
    {
      "given": "Rui",
      "family": "Wang"
    },
    {
      "given": "H.L.",
      "family": "Chen"
    },
    {
      "given": "Kaitai",
      "family": "Liang"
    }
  ],
  "container-title": "Proceedings of the 3rd Workshop on Cyber-Security Arms Race",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3474374.3486916",
  "DOI": "10.1145/3474374.3486916"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3474374.3486916`, OpenAlex `W3214248890`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `39` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `82d7f431556601290cb47a77954970da72437297f8b89fdf28035f8507ce62de`) are staged outside version control under gitignored `literature/downloads/metadata/tjiam-2021-your-smart-contracts.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
