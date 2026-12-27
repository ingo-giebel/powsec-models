---
title: "Mind the gap in the mining game"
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
reference_key: "kim-2025-mind-gap-mining"
---
# Mind the gap in the mining game

This record registers and evaluates *Mind the gap in the mining game* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kim, K., & Seo, D. (2025). *Mind the gap in the mining game*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2025.2583378).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kim-2025-mind-gap-mining",
  "type": "article-journal",
  "title": "Mind the gap in the mining game",
  "author": [
    {
      "given": "Kyoung-Kuk",
      "family": "Kim"
    },
    {
      "given": "Donghwa",
      "family": "Seo"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697688.2025.2583378",
  "DOI": "10.1080/14697688.2025.2583378"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2025.2583378`, arXiv `2606.03153`, OpenAlex `W4416354516`). Inspected abstract and bibliographic scope (964 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1201308` bytes, SHA-256 `03cad11df329fb9dc9823e0e0068818649c699e5c4e96eccd8249d6912a28aa8`) and full registry metadata snapshot (SHA-256 `04e6919ad9bc78e13151e2899e3957ecb4bcbafaca33003e7c48b8015350538f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
