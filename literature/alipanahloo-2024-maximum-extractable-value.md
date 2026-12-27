---
title: "Maximum Extractable Value (MEV) Mitigation Approaches in Ethereum and Layer-2 Chains: A Comprehensive Survey"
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
reference_key: "alipanahloo-2024-maximum-extractable-value"
---
# Maximum Extractable Value (MEV) Mitigation Approaches in Ethereum and Layer-2 Chains: A Comprehensive Survey

This record registers and evaluates *Maximum Extractable Value (MEV) Mitigation Approaches in Ethereum and Layer-2 Chains: A Comprehensive Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alipanahloo, Z., Hafid, A. S., & Zhang, K. (2024). *Maximum Extractable Value (MEV) Mitigation Approaches in Ethereum and Layer-2 Chains: A Comprehensive Survey*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2024.3514375).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alipanahloo-2024-maximum-extractable-value",
  "type": "article-journal",
  "title": "Maximum Extractable Value (MEV) Mitigation Approaches in Ethereum and Layer-2 Chains: A Comprehensive Survey",
  "author": [
    {
      "given": "Zeinab",
      "family": "Alipanahloo"
    },
    {
      "given": "Abdelhakim Senhaji",
      "family": "Hafid"
    },
    {
      "given": "Kaiwen",
      "family": "Zhang"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2024.3514375",
  "DOI": "10.1109/access.2024.3514375"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2024.3514375`, arXiv `2407.19572`, OpenAlex `W4405179263`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `36` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5d30dd412f808c4e70f78ecd6ea33fba4a69283550cba98e41d3d8b694723cb1`) are staged outside version control under gitignored `literature/downloads/metadata/alipanahloo-2024-maximum-extractable-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
