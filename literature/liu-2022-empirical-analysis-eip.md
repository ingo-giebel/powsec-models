---
title: "Empirical Analysis of EIP-1559: Transaction Fees, Waiting Times, and Consensus Security"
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
reference_key: "liu-2022-empirical-analysis-eip"
---
# Empirical Analysis of EIP-1559: Transaction Fees, Waiting Times, and Consensus Security

This record registers and evaluates *Empirical Analysis of EIP-1559: Transaction Fees, Waiting Times, and Consensus Security* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Y., Lu, Y., Nayak, K., Zhang, F., Zhang, L., & Zhao, Y. (2022). *Empirical Analysis of EIP-1559: Transaction Fees, Waiting Times, and Consensus Security*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3548606.3559341).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2022-empirical-analysis-eip",
  "type": "paper-conference",
  "title": "Empirical Analysis of EIP-1559: Transaction Fees, Waiting Times, and Consensus Security",
  "author": [
    {
      "given": "Yulin",
      "family": "Liu"
    },
    {
      "given": "Yuxuan",
      "family": "Lu"
    },
    {
      "given": "Kartik",
      "family": "Nayak"
    },
    {
      "given": "Fan",
      "family": "Zhang"
    },
    {
      "given": "Luyao",
      "family": "Zhang"
    },
    {
      "given": "Yinhong",
      "family": "Zhao"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1145/3548606.3559341",
  "DOI": "10.1145/3548606.3559341"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3548606.3559341`, arXiv `2201.05574`, OpenAlex `W4221147467`). Inspected abstract and bibliographic scope (1025 characters of registry abstract text; `163` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d0c8c48c7f2398c8e793037a318b4e8ae720cfce6adaddfc25b7c99f415f5889`) are staged outside version control under gitignored `literature/downloads/metadata/liu-2022-empirical-analysis-eip.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `21/25`, coupled-model relevance `22/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
