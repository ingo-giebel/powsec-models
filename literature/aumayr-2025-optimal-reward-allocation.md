---
title: "Optimal Reward Allocation via Proportional Splitting"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "aumayr-2025-optimal-reward-allocation"
---
# Optimal Reward Allocation via Proportional Splitting

This record registers and evaluates *Optimal Reward Allocation via Proportional Splitting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aumayr, L., Avarikioti, Z., Karakostas, D., Kreder, K., & Shastry, S. (2025). *Optimal Reward Allocation via Proportional Splitting*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2503.10185), DOI [10.48550/arxiv.2503.10185](https://doi.org/10.48550/arxiv.2503.10185).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aumayr-2025-optimal-reward-allocation",
  "type": "report",
  "title": "Optimal Reward Allocation via Proportional Splitting",
  "author": [
    {
      "given": "Lukas",
      "family": "Aumayr"
    },
    {
      "given": "Zeta",
      "family": "Avarikioti"
    },
    {
      "given": "Dimitris",
      "family": "Karakostas"
    },
    {
      "given": "Karl",
      "family": "Kreder"
    },
    {
      "given": "Shreekara",
      "family": "Shastry"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2503.10185",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://arxiv.org/abs/2503.10185",
  "DOI": "10.48550/arxiv.2503.10185"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2503.10185`, arXiv `2503.10185`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `600347` bytes, SHA-256 `7c5f90e86503e7b28f92e2e564f90736b427a11621e30738877bfda42586f1c3`) and full registry metadata snapshot (SHA-256 `2e450b3d158b837378286b742548b0c5d084fb65701ed286bf47599268d08276`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
