---
title: "How Can Incentive Mechanisms and Blockchain Benefit with Each Other? A Survey"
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
reference_key: "han-2022-how-can-incentive"
---
# How Can Incentive Mechanisms and Blockchain Benefit with Each Other? A Survey

This record registers and evaluates *How Can Incentive Mechanisms and Blockchain Benefit with Each Other? A Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Han, R., Yan, Z., Liang, X., & Yang, L. T. (2022). *How Can Incentive Mechanisms and Blockchain Benefit with Each Other? A Survey*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3539604).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "han-2022-how-can-incentive",
  "type": "article-journal",
  "title": "How Can Incentive Mechanisms and Blockchain Benefit with Each Other? A Survey",
  "author": [
    {
      "given": "Rong",
      "family": "Han"
    },
    {
      "given": "Zheng",
      "family": "Yan"
    },
    {
      "given": "Xueqin",
      "family": "Liang"
    },
    {
      "given": "Laurence Tianruo",
      "family": "Yang"
    }
  ],
  "container-title": "ACM Computing Surveys",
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
  "URL": "https://doi.org/10.1145/3539604",
  "DOI": "10.1145/3539604"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3539604`, OpenAlex `W4281786985`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `149` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3faf49d30d7d98738042d5fd1d2930205ecd24b58ef3a413eaed64574d6a7eef`) are staged outside version control under gitignored `literature/downloads/metadata/han-2022-how-can-incentive.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
