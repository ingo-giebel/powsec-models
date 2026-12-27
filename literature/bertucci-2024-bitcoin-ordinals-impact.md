---
title: "Bitcoin Ordinals: Determinants and impact on total transaction fees"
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
reference_key: "bertucci-2024-bitcoin-ordinals-impact"
---
# Bitcoin Ordinals: Determinants and impact on total transaction fees

This record registers and evaluates *Bitcoin Ordinals: Determinants and impact on total transaction fees* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bertucci, L. (2024). *Bitcoin Ordinals: Determinants and impact on total transaction fees*. Research in International Business and Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ribaf.2024.102338).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bertucci-2024-bitcoin-ordinals-impact",
  "type": "article-journal",
  "title": "Bitcoin Ordinals: Determinants and impact on total transaction fees",
  "author": [
    {
      "given": "Louis",
      "family": "Bertucci"
    }
  ],
  "container-title": "Research in International Business and Finance",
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
  "URL": "https://doi.org/10.1016/j.ribaf.2024.102338",
  "DOI": "10.1016/j.ribaf.2024.102338"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ribaf.2024.102338`, OpenAlex `W4393238073`). Inspected registry bibliographic record, venue classification, and citation metadata (`23` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e69b12adc88afbfa374d7de1052d4a7db769fd149dfeecc651a9d9a2e8d63670`) are staged outside version control under gitignored `literature/downloads/metadata/bertucci-2024-bitcoin-ordinals-impact.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Bertucci (2024) RIBAF empirical impact of Ordinals inscriptions on Bitcoin transaction fees and miner revenue. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
