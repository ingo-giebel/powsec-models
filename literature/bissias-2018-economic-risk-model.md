---
title: "Using Economic Risk to Model Miner Hash Rate Allocation in Cryptocurrencies"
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
reference_key: "bissias-2018-economic-risk-model"
---
# Using Economic Risk to Model Miner Hash Rate Allocation in Cryptocurrencies

This record registers and evaluates *Using Economic Risk to Model Miner Hash Rate Allocation in Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bissias, G. D., Levine, B. N., & Thibodeau, D. (2018). *Using Economic Risk to Model Miner Hash Rate Allocation in Cryptocurrencies*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-030-00305-0_12).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bissias-2018-economic-risk-model",
  "type": "paper-conference",
  "title": "Using Economic Risk to Model Miner Hash Rate Allocation in Cryptocurrencies",
  "author": [
    {
      "given": "George Dean",
      "family": "Bissias"
    },
    {
      "given": "Brian Neil",
      "family": "Levine"
    },
    {
      "given": "David",
      "family": "Thibodeau"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1007/978-3-030-00305-0_12",
  "DOI": "10.1007/978-3-030-00305-0_12"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-030-00305-0_12`, arXiv `1806.07189`, OpenAlex `W2809512071`). Inspected registry bibliographic record, venue classification, and citation metadata (`49` recorded citations at verification). A verified local artifact (`application/pdf`, `799583` bytes, SHA-256 `de84370d148f18903d8dcea533bba875d8ce24802fc8e540faceb405271b41b4`) and full registry metadata snapshot (SHA-256 `d80907aeefd54cdcd6a7fa39140e543f723bd3c4e699be188b106b789451b49f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
