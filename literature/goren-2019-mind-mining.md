---
title: "Mind the Mining"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "goren-2019-mind-mining"
---
# Mind the Mining

This record registers and evaluates *Mind the Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Goren, G., & Spiegelman, A. (2019). *Mind the Mining*. ACM Conference on Economics and Computation (EC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3328526.3329566).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "goren-2019-mind-mining",
  "type": "paper-conference",
  "title": "Mind the Mining",
  "author": [
    {
      "given": "Guy",
      "family": "Goren"
    },
    {
      "given": "Alexander",
      "family": "Spiegelman"
    }
  ],
  "container-title": "ACM Conference on Economics and Computation (EC)",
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
  "URL": "https://doi.org/10.1145/3328526.3329566",
  "DOI": "10.1145/3328526.3329566"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3328526.3329566`, OpenAlex `W2920504514`). Inspected abstract and bibliographic scope (947 characters of registry abstract text; `48` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a131bf6874ce04a42d2d65064652809f087f4a131df36490ebfec4ed515e623e`) are staged outside version control under gitignored `literature/downloads/metadata/goren-2019-mind-mining.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Goren & Spiegelman EC'19 mind-the-mining-gap zero-subsidy game equilibrium. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
