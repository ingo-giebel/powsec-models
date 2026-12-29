---
title: "Model Checking Bitcoin and other Proof-of-Work Consensus Protocols"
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
reference_key: "digiacomo-2020-model-checking-bitcoin"
---
# Model Checking Bitcoin and other Proof-of-Work Consensus Protocols

This record registers and evaluates *Model Checking Bitcoin and other Proof-of-Work Consensus Protocols* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

DiGiacomo-Castillo, M., Liang, Y., Pal, A., & Mitchell, J. C. (2020). *Model Checking Bitcoin and other Proof-of-Work Consensus Protocols*. IEEE International Conference on Blockchain (Blockchain). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/blockchain50366.2020.00051).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "digiacomo-2020-model-checking-bitcoin",
  "type": "paper-conference",
  "title": "Model Checking Bitcoin and other Proof-of-Work Consensus Protocols",
  "author": [
    {
      "given": "Max",
      "family": "DiGiacomo-Castillo"
    },
    {
      "given": "Yiyun",
      "family": "Liang"
    },
    {
      "given": "Advay",
      "family": "Pal"
    },
    {
      "given": "John C.",
      "family": "Mitchell"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain (Blockchain)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1109/blockchain50366.2020.00051",
  "DOI": "10.1109/blockchain50366.2020.00051"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/blockchain50366.2020.00051`, arXiv `2007.08644`, OpenAlex `W3043639400`). Inspected abstract and bibliographic scope (827 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `394895` bytes, SHA-256 `e298cf35fa63d2abddcde543345fd221360c1f76627059a9e3321033e937654a`) and full registry metadata snapshot (SHA-256 `b8eda032ca82287bf79569606b67ce5ede38ed6e7debe7be58128f8c612c2fb6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
