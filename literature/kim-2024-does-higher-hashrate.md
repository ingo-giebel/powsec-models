---
title: "Does a higher hashrate strengthen Bitcoin network security?"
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
reference_key: "kim-2024-does-higher-hashrate"
---
# Does a higher hashrate strengthen Bitcoin network security?

This record registers and evaluates *Does a higher hashrate strengthen Bitcoin network security?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kim, D., Ryu, D., & Webb, R. I. (2024). *Does a higher hashrate strengthen Bitcoin network security?*. Financial Innovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s40854-023-00599-8).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kim-2024-does-higher-hashrate",
  "type": "article-journal",
  "title": "Does a higher hashrate strengthen Bitcoin network security?",
  "author": [
    {
      "given": "Daehan",
      "family": "Kim"
    },
    {
      "given": "Doojin",
      "family": "Ryu"
    },
    {
      "given": "Robert I.",
      "family": "Webb"
    }
  ],
  "container-title": "Financial Innovation",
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
  "URL": "https://doi.org/10.1186/s40854-023-00599-8",
  "DOI": "10.1186/s40854-023-00599-8"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s40854-023-00599-8`, OpenAlex `W4399333584`). Inspected abstract and bibliographic scope (892 characters of registry abstract text; `16` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8e65637d5e3ff3490741ded8982b1b7014a9167a9d79f266474241b4d140a0bb`) are staged outside version control under gitignored `literature/downloads/metadata/kim-2024-does-higher-hashrate.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
