---
title: "What drives Bitcoin fees? Using SegWit to assess Bitcoin’s long-run sustainability"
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
reference_key: "brown-2022-what-drives-bitcoin"
---
# What drives Bitcoin fees? Using SegWit to assess Bitcoin’s long-run sustainability

This record registers and evaluates *What drives Bitcoin fees? Using SegWit to assess Bitcoin’s long-run sustainability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brown, C., Chiu, J., & Koeppl, T. V. (2022). *What drives Bitcoin fees? Using SegWit to assess Bitcoin’s long-run sustainability*. The Journal of Financial Market Infrastructures. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21314/jfmi.2021.014).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brown-2022-what-drives-bitcoin",
  "type": "article-journal",
  "title": "What drives Bitcoin fees? Using SegWit to assess Bitcoin\u2019s long-run sustainability",
  "author": [
    {
      "given": "Collin",
      "family": "Brown"
    },
    {
      "given": "Jonathan",
      "family": "Chiu"
    },
    {
      "given": "Thorsten V.",
      "family": "Koeppl"
    }
  ],
  "container-title": "The Journal of Financial Market Infrastructures",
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
  "URL": "https://doi.org/10.21314/jfmi.2021.014",
  "DOI": "10.21314/jfmi.2021.014"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21314/jfmi.2021.014`, OpenAlex `W3046209501`). Inspected abstract and bibliographic scope (711 characters of registry abstract text; `21` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `df1e36d3256ae995788c848ed818da60270a14359bffe400cce17495f44bf3d3`) are staged outside version control under gitignored `literature/downloads/metadata/brown-2022-what-drives-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
