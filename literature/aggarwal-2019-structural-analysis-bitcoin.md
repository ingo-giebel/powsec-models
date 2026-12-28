---
title: "A Structural Analysis of Bitcoin Cash's Emergency Difficulty Adjustment Algorithm"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "aggarwal-2019-structural-analysis-bitcoin"
---
# A Structural Analysis of Bitcoin Cash's Emergency Difficulty Adjustment Algorithm

This record registers and evaluates *A Structural Analysis of Bitcoin Cash's Emergency Difficulty Adjustment Algorithm* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aggarwal, V., & Tan, Y. (2019). *A Structural Analysis of Bitcoin Cash's Emergency Difficulty Adjustment Algorithm*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3383739).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aggarwal-2019-structural-analysis-bitcoin",
  "type": "report",
  "title": "A Structural Analysis of Bitcoin Cash's Emergency Difficulty Adjustment Algorithm",
  "author": [
    {
      "given": "Vipul",
      "family": "Aggarwal"
    },
    {
      "given": "Yong",
      "family": "Tan"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.3383739",
  "DOI": "10.2139/ssrn.3383739"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3383739`, OpenAlex `W2997967831`). Inspected registry bibliographic record, venue classification, and citation metadata (`12` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `67ae26f16543c30ffe3e24f47e96f9d1f0c6fcbc389de109dd0b3ac454bea25d`) are staged outside version control under gitignored `literature/downloads/metadata/aggarwal-2019-structural-analysis-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `22/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Aggarwal & Tan (2019, SSRN 3383739) empirical structural analysis of Bitcoin Cash's Emergency Difficulty Adjustment (EDA) oscillation regime and strategic miner switching. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
