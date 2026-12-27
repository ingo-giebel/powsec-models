---
title: "Monopoly without a Monopolist: An Economic Analysis of the Bitcoin Payment System"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "huberman-2021-monopoly-without-monopolist"
---
# Monopoly without a Monopolist: An Economic Analysis of the Bitcoin Payment System

This record registers and evaluates *Monopoly without a Monopolist: An Economic Analysis of the Bitcoin Payment System* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huberman, G., Leshno, J. D., & Moallemi, C. C. (2021). *Monopoly without a Monopolist: An Economic Analysis of the Bitcoin Payment System*. The Review of Economic Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/restud/rdab014).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huberman-2021-monopoly-without-monopolist",
  "type": "article-journal",
  "title": "Monopoly without a Monopolist: An Economic Analysis of the Bitcoin Payment System",
  "author": [
    {
      "given": "Gur",
      "family": "Huberman"
    },
    {
      "given": "Jacob D.",
      "family": "Leshno"
    },
    {
      "given": "Ciamac C.",
      "family": "Moallemi"
    }
  ],
  "container-title": "The Review of Economic Studies",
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
  "URL": "https://doi.org/10.1093/restud/rdab014",
  "DOI": "10.1093/restud/rdab014"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/restud/rdab014`, OpenAlex `W3138950545`). Inspected abstract and bibliographic scope (1106 characters of registry abstract text; `329` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a7a7754aa278b5a6354a409f199586eccb2245c7350f15d713f0a61b97d6dd63`) are staged outside version control under gitignored `literature/downloads/metadata/huberman-2021-monopoly-without-monopolist.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Huberman-Leshno-Moallemi (2021) ReStud queueing-auction equilibrium of Bitcoin congestion fees. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
