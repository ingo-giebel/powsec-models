---
title: "From mining to markets: The evolution of bitcoin transaction fees"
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
reference_key: "easley-2019-mining-markets-evolution"
---
# From mining to markets: The evolution of bitcoin transaction fees

This record registers and evaluates *From mining to markets: The evolution of bitcoin transaction fees* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Easley, D. A., O’Hara, M., & Basu, S. (2019). *From mining to markets: The evolution of bitcoin transaction fees*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfineco.2019.03.004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "easley-2019-mining-markets-evolution",
  "type": "article-journal",
  "title": "From mining to markets: The evolution of bitcoin transaction fees",
  "author": [
    {
      "given": "David A.",
      "family": "Easley"
    },
    {
      "given": "Maureen",
      "family": "O\u2019Hara"
    },
    {
      "given": "Soumya",
      "family": "Basu"
    }
  ],
  "container-title": "Journal of Financial Economics",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1016/j.jfineco.2019.03.004",
  "DOI": "10.1016/j.jfineco.2019.03.004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfineco.2019.03.004`, OpenAlex `W3122067257`). Inspected registry bibliographic record, venue classification, and citation metadata (`742` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3fe6e9538bb73d566654aed9bb5dc30f81deed720ad53f4d4851fccf2137c06b`) are staged outside version control under gitignored `literature/downloads/metadata/easley-2019-mining-markets-evolution.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Easley-O'Hara-Basu (2019) JFE game-theoretic transition from block subsidies to fee markets. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
