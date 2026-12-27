---
title: "A Survey on Security and Privacy Issues of Bitcoin"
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
reference_key: "conti-2018-survey-security-privacy"
---
# A Survey on Security and Privacy Issues of Bitcoin

This record registers and evaluates *A Survey on Security and Privacy Issues of Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Conti, M., Kumar, E. S., Lal, C., & Ruj, S. (2018). *A Survey on Security and Privacy Issues of Bitcoin*. IEEE Communications Surveys & Tutorials. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/comst.2018.2842460).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "conti-2018-survey-security-privacy",
  "type": "article-journal",
  "title": "A Survey on Security and Privacy Issues of Bitcoin",
  "author": [
    {
      "given": "Mauro",
      "family": "Conti"
    },
    {
      "given": "E. Sandeep",
      "family": "Kumar"
    },
    {
      "given": "Chhagan",
      "family": "Lal"
    },
    {
      "given": "Sushmita",
      "family": "Ruj"
    }
  ],
  "container-title": "IEEE Communications Surveys & Tutorials",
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
  "URL": "https://doi.org/10.1109/comst.2018.2842460",
  "DOI": "10.1109/comst.2018.2842460"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/comst.2018.2842460`, arXiv `1706.00916`, OpenAlex `W2624307925`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1415` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1037871` bytes, SHA-256 `96e287e1c16eb5d42ade76def27b5350c88d6a7b24356905251f077a530b2ce2`) and full registry metadata snapshot (SHA-256 `4ea3db0f58bb71063ea72f05cb1247f382b17596184b3a1272e40e10a3be1120`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
