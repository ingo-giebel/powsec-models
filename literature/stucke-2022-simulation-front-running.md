---
title: "Simulation of Front-Running Attacks and Privacy Mitigations in Ethereum Blockchain"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "stucke-2022-simulation-front-running"
---
# Simulation of Front-Running Attacks and Privacy Mitigations in Ethereum Blockchain

This record registers and evaluates *Simulation of Front-Running Attacks and Privacy Mitigations in Ethereum Blockchain* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Stucke, Z., Constantinides, T., & Cartlidge, J. (2022). *Simulation of Front-Running Attacks and Privacy Mitigations in Ethereum Blockchain*. European Modeling and Simulation Symposium (EMSS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.46354/i3m.2022.emss.041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "stucke-2022-simulation-front-running",
  "type": "paper-conference",
  "title": "Simulation of Front-Running Attacks and Privacy Mitigations in Ethereum Blockchain",
  "author": [
    {
      "given": "Zachary",
      "family": "Stucke"
    },
    {
      "given": "Theodoros",
      "family": "Constantinides"
    },
    {
      "given": "John",
      "family": "Cartlidge"
    }
  ],
  "container-title": "European Modeling and Simulation Symposium (EMSS)",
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
  "URL": "https://doi.org/10.46354/i3m.2022.emss.041",
  "DOI": "10.46354/i3m.2022.emss.041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.46354/i3m.2022.emss.041`, OpenAlex `W4313025221`). Inspected abstract and bibliographic scope (901 characters of registry abstract text; `13` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `508325dbeae093da897be882a7703859a1292ec17a6788c68b9d2abce936e7f9`) are staged outside version control under gitignored `literature/downloads/metadata/stucke-2022-simulation-front-running.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
