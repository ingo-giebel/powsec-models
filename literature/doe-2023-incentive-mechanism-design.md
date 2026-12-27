---
title: "Incentive Mechanism Design for Mitigating Frontrunning and Transaction Reordering in Decentralized Exchanges"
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
reference_key: "doe-2023-incentive-mechanism-design"
---
# Incentive Mechanism Design for Mitigating Frontrunning and Transaction Reordering in Decentralized Exchanges

This record registers and evaluates *Incentive Mechanism Design for Mitigating Frontrunning and Transaction Reordering in Decentralized Exchanges* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Doe, D. M., Li, J., Niyato, D. T., Wang, L., & Han, Z. (2023). *Incentive Mechanism Design for Mitigating Frontrunning and Transaction Reordering in Decentralized Exchanges*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2023.3236891).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "doe-2023-incentive-mechanism-design",
  "type": "article-journal",
  "title": "Incentive Mechanism Design for Mitigating Frontrunning and Transaction Reordering in Decentralized Exchanges",
  "author": [
    {
      "given": "Daniel Mawunyo",
      "family": "Doe"
    },
    {
      "given": "Jing",
      "family": "Li"
    },
    {
      "given": "Dusit Tao",
      "family": "Niyato"
    },
    {
      "given": "Li",
      "family": "Wang"
    },
    {
      "given": "Zhu",
      "family": "Han"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2023.3236891",
  "DOI": "10.1109/access.2023.3236891"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2023.3236891`, OpenAlex `W4316021955`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `17004385` bytes, SHA-256 `a6eca5a3a3dfdbdea6657f54402b2c17aa1be888f8dfc84d750c88bae8c04659`) and full registry metadata snapshot (SHA-256 `775475ad86076e4c1303570938300ac7e371fd63edf4b17250eaceccce42a285`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
