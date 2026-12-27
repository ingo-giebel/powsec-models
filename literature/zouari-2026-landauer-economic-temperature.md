---
title: "Landauer-Based Economic Temperature in Blockspace Markets: Evidence from Bitcoin and Ethereum"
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
reference_key: "zouari-2026-landauer-economic-temperature"
---
# Landauer-Based Economic Temperature in Blockspace Markets: Evidence from Bitcoin and Ethereum

This record registers and evaluates *Landauer-Based Economic Temperature in Blockspace Markets: Evidence from Bitcoin and Ethereum* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zouari, M., Alon, I., & Shtudiner, Z. (2026). *Landauer-Based Economic Temperature in Blockspace Markets: Evidence from Bitcoin and Ethereum*. Entropy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/e28050508).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zouari-2026-landauer-economic-temperature",
  "type": "article-journal",
  "title": "Landauer-Based Economic Temperature in Blockspace Markets: Evidence from Bitcoin and Ethereum",
  "author": [
    {
      "given": "Michael",
      "family": "Zouari"
    },
    {
      "given": "Ilan",
      "family": "Alon"
    },
    {
      "given": "Ze\u2019ev",
      "family": "Shtudiner"
    }
  ],
  "container-title": "Entropy",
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
  "URL": "https://doi.org/10.3390/e28050508",
  "DOI": "10.3390/e28050508"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/e28050508`, OpenAlex `W7160122887`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0c430c9806008079728343049c63b11e4e5db14225a1d5f4cddd99d7fb6c7ab0`) are staged outside version control under gitignored `literature/downloads/metadata/zouari-2026-landauer-economic-temperature.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
