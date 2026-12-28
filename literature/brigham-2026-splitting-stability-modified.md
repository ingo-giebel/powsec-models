---
title: "Splitting for Stability: a Modified Reward Scheme for Transaction-Fee-Only Regimes"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "brigham-2026-splitting-stability-modified"
---
# Splitting for Stability: a Modified Reward Scheme for Transaction-Fee-Only Regimes

This record registers and evaluates *Splitting for Stability: a Modified Reward Scheme for Transaction-Fee-Only Regimes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brigham, E., Chen, B., & Hopper, N. (2026). *Splitting for Stability: a Modified Reward Scheme for Transaction-Fee-Only Regimes*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2611.13252).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brigham-2026-splitting-stability-modified",
  "type": "report",
  "title": "Splitting for Stability: a Modified Reward Scheme for Transaction-Fee-Only Regimes",
  "author": [
    {
      "given": "Eric",
      "family": "Brigham"
    },
    {
      "given": "Baigang",
      "family": "Chen"
    },
    {
      "given": "Nicholas",
      "family": "Hopper"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.48550/arxiv.2611.13252",
  "DOI": "10.48550/arxiv.2611.13252"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2611.13252`, arXiv `2611.13252`, OpenAlex `W7225772433`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3301905` bytes, SHA-256 `90fe3d560e30948bc84c1457891550be427689b264af51ce357431c1949663fd`) and full registry metadata snapshot (SHA-256 `b681445bbb806c15bc5fd08193ab2044b9fc1e6a3bd4724c68ede581f7187074`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
