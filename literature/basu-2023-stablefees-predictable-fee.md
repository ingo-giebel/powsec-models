---
title: "StableFees: A Predictable Fee Market for Cryptocurrencies"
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
reference_key: "basu-2023-stablefees-predictable-fee"
---
# StableFees: A Predictable Fee Market for Cryptocurrencies

This record registers and evaluates *StableFees: A Predictable Fee Market for Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Basu, S., Easley, D. A., O’Hara, M., & Sirer, E. G. (2023). *StableFees: A Predictable Fee Market for Cryptocurrencies*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2023.4735).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "basu-2023-stablefees-predictable-fee",
  "type": "article-journal",
  "title": "StableFees: A Predictable Fee Market for Cryptocurrencies",
  "author": [
    {
      "given": "Soumya",
      "family": "Basu"
    },
    {
      "given": "David A.",
      "family": "Easley"
    },
    {
      "given": "Maureen",
      "family": "O\u2019Hara"
    },
    {
      "given": "Emin G\u00fcn",
      "family": "Sirer"
    }
  ],
  "container-title": "Management Science",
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
  "URL": "https://doi.org/10.1287/mnsc.2023.4735",
  "DOI": "10.1287/mnsc.2023.4735"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2023.4735`, arXiv `1901.06830`, OpenAlex `W4362475188`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `129` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8242dfc078672f64a15c990626ab5352a69d0e0b34cc1d6868b2fb6ed0926225`) are staged outside version control under gitignored `literature/downloads/metadata/basu-2023-stablefees-predictable-fee.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Basu-Easley-O'Hara-Sirer Management Science StableFees second-price smoothing mechanism. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
