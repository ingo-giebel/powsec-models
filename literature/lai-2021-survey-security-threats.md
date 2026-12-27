---
title: "A Survey on Security Threats and Solutions of Bitcoin"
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
reference_key: "lai-2021-survey-security-threats"
---
# A Survey on Security Threats and Solutions of Bitcoin

This record registers and evaluates *A Survey on Security Threats and Solutions of Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lai, L., Zhou, T., Cai, Z., Liang, Z., & Bai, H. (2021). *A Survey on Security Threats and Solutions of Bitcoin*. Journal of Cyber Security. Retrieved December 7, 2026, from [primary source](https://doi.org/10.32604/jcs.2021.016349).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lai-2021-survey-security-threats",
  "type": "article-journal",
  "title": "A Survey on Security Threats and Solutions of Bitcoin",
  "author": [
    {
      "given": "Le",
      "family": "Lai"
    },
    {
      "given": "Tongqing",
      "family": "Zhou"
    },
    {
      "given": "Zhiping",
      "family": "Cai"
    },
    {
      "given": "Zhiyao",
      "family": "Liang"
    },
    {
      "given": "Hao",
      "family": "Bai"
    }
  ],
  "container-title": "Journal of Cyber Security",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.32604/jcs.2021.016349",
  "DOI": "10.32604/jcs.2021.016349"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.32604/jcs.2021.016349`, OpenAlex `W3158062363`). Inspected abstract and bibliographic scope (941 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `695763` bytes, SHA-256 `bbb7dea6d664d1142cefb5be8f9417527b5352acc563171aafabd0507de5e66e`) and full registry metadata snapshot (SHA-256 `db241a8cd0f893dea15d63eeb3c2a4c6a121b1e75fe0633d2d9a126b969f2c69`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
