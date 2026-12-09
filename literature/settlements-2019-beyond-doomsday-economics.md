---
title: "Beyond the Doomsday Economics of “Proof-of-Work” in Cryptocurrencies"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "settlements-2019-beyond-doomsday-economics"
---
# Beyond the Doomsday Economics of “Proof-of-Work” in Cryptocurrencies

This record registers and evaluates *Beyond the Doomsday Economics of “Proof-of-Work” in Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Settlements, B. f. I., & Auer, R. A. (2019). *Beyond the Doomsday Economics of “Proof-of-Work” in Cryptocurrencies*. Scholarly Publication. Retrieved December 7, 2026, from [primary source](https://doi.org/10.24149/gwp355).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "settlements-2019-beyond-doomsday-economics",
  "type": "article-journal",
  "title": "Beyond the Doomsday Economics of \u201cProof-of-Work\u201d in Cryptocurrencies",
  "author": [
    {
      "given": "Bank for International",
      "family": "Settlements"
    },
    {
      "given": "Raphael A.",
      "family": "Auer"
    }
  ],
  "container-title": "Scholarly Publication",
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
  "URL": "https://doi.org/10.24149/gwp355",
  "DOI": "10.24149/gwp355"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.24149/gwp355`, OpenAlex `W2910890442`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `124` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1b4681fa21c6679e9ccceaef270b4c20b565ae0d50f3a92a3fc350aa74c4ef83`) are staged outside version control under gitignored `literature/downloads/metadata/settlements-2019-beyond-doomsday-economics.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
