---
title: "An Empirical Study on Governance in Bitcoin’s Consensus Evolution"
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
reference_key: "notland-2025-empirical-study-governance"
---
# An Empirical Study on Governance in Bitcoin’s Consensus Evolution

This record registers and evaluates *An Empirical Study on Governance in Bitcoin’s Consensus Evolution* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Notland, J. S., Nowostawski, M., & Li, J. (2025). *An Empirical Study on Governance in Bitcoin’s Consensus Evolution*. ACM Transactions on Software Engineering and Methodology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3699600).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "notland-2025-empirical-study-governance",
  "type": "article-journal",
  "title": "An Empirical Study on Governance in Bitcoin\u2019s Consensus Evolution",
  "author": [
    {
      "given": "Jakob Svennevik",
      "family": "Notland"
    },
    {
      "given": "Mariusz",
      "family": "Nowostawski"
    },
    {
      "given": "Jingyue",
      "family": "Li"
    }
  ],
  "container-title": "ACM Transactions on Software Engineering and Methodology",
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
  "URL": "https://doi.org/10.1145/3699600",
  "DOI": "10.1145/3699600"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3699600`, arXiv `2305.04079`, OpenAlex `W4403297672`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `5645619` bytes, SHA-256 `37b14233ae7f483da4bd755c30de4857b919df9e29ef464fc032440b3d0cc813`) and full registry metadata snapshot (SHA-256 `f400acaa8ee07bafe87dd5b1e959bc19abb90f7d66e0475b299a407cb6de8723`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
