---
title: "Boom, Bust, and Bitcoin: Bitcoin-Bubbles as Innovation Accelerators"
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
reference_key: "huber-2022-boom-bust-bitcoin"
---
# Boom, Bust, and Bitcoin: Bitcoin-Bubbles as Innovation Accelerators

This record registers and evaluates *Boom, Bust, and Bitcoin: Bitcoin-Bubbles as Innovation Accelerators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huber, T. A., & Sornette, D. (2022). *Boom, Bust, and Bitcoin: Bitcoin-Bubbles as Innovation Accelerators*. Journal of Economic Issues. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/00213624.2022.2020023).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huber-2022-boom-bust-bitcoin",
  "type": "article-journal",
  "title": "Boom, Bust, and Bitcoin: Bitcoin-Bubbles as Innovation Accelerators",
  "author": [
    {
      "given": "Tobias A.",
      "family": "Huber"
    },
    {
      "given": "Didier",
      "family": "Sornette"
    }
  ],
  "container-title": "Journal of Economic Issues",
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
  "URL": "https://doi.org/10.1080/00213624.2022.2020023",
  "DOI": "10.1080/00213624.2022.2020023"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/00213624.2022.2020023`, arXiv `2005.06464`, OpenAlex `W3024709935`). Inspected abstract and bibliographic scope (877 characters of registry abstract text; `52` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1001816` bytes, SHA-256 `86a9e3738e04843a51a78ca9bd2a6f660096e9007de92ecf17817a9f18524a79`) and full registry metadata snapshot (SHA-256 `3918853aa5a7571095aa12335179122dc01fb7b0524f98c7886e99fe3c1223de`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
