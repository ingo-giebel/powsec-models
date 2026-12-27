---
title: "The Microeconomics of Cryptocurrencies"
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
reference_key: "ha-2022-microeconomics-cryptocurrencies"
---
# The Microeconomics of Cryptocurrencies

This record registers and evaluates *The Microeconomics of Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hałaburda, H., Haeringer, G., Gans, J. S., & Gandal, N. (2022). *The Microeconomics of Cryptocurrencies*. Journal of Economic Literature. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1257/jel.20201593).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ha-2022-microeconomics-cryptocurrencies",
  "type": "article-journal",
  "title": "The Microeconomics of Cryptocurrencies",
  "author": [
    {
      "given": "Hanna",
      "family": "Ha\u0142aburda"
    },
    {
      "given": "Guillaume",
      "family": "Haeringer"
    },
    {
      "given": "Joshua S.",
      "family": "Gans"
    },
    {
      "given": "Neil",
      "family": "Gandal"
    }
  ],
  "container-title": "Journal of Economic Literature",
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
  "URL": "https://doi.org/10.1257/jel.20201593",
  "DOI": "10.1257/jel.20201593"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1257/jel.20201593`, OpenAlex `W4294287235`). Inspected abstract and bibliographic scope (800 characters of registry abstract text; `150` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d118cb7780507618ab46ca257c2649d1c451d5f0847599ff15ba7a50fab01d23`) are staged outside version control under gitignored `literature/downloads/metadata/ha-2022-microeconomics-cryptocurrencies.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
