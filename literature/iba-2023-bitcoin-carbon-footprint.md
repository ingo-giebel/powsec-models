---
title: "Bitcoin’s Carbon Footprint Revisited: Proof of Work Mining for Renewable Energy Expansion"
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
reference_key: "iba-2023-bitcoin-carbon-footprint"
---
# Bitcoin’s Carbon Footprint Revisited: Proof of Work Mining for Renewable Energy Expansion

This record registers and evaluates *Bitcoin’s Carbon Footprint Revisited: Proof of Work Mining for Renewable Energy Expansion* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ibañez, J. I., & Freier, A. (2023). *Bitcoin’s Carbon Footprint Revisited: Proof of Work Mining for Renewable Energy Expansion*. Challenges. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/challe14030035).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "iba-2023-bitcoin-carbon-footprint",
  "type": "article-journal",
  "title": "Bitcoin\u2019s Carbon Footprint Revisited: Proof of Work Mining for Renewable Energy Expansion",
  "author": [
    {
      "given": "Juan Ignacio",
      "family": "Iba\u00f1ez"
    },
    {
      "given": "Alexander",
      "family": "Freier"
    }
  ],
  "container-title": "Challenges",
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
  "URL": "https://doi.org/10.3390/challe14030035",
  "DOI": "10.3390/challe14030035"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/challe14030035`, OpenAlex `W4385654491`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `30` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `33de9c25302c655cad625013888bba1dae9d77dec8bfc8664ab4c78791c3b466`) are staged outside version control under gitignored `literature/downloads/metadata/iba-2023-bitcoin-carbon-footprint.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
