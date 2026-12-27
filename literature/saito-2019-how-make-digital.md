---
title: "How to make a digital currency on a blockchain stable"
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
reference_key: "saito-2019-how-make-digital"
---
# How to make a digital currency on a blockchain stable

This record registers and evaluates *How to make a digital currency on a blockchain stable* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Saito, K., & Iwamura, M. (2019). *How to make a digital currency on a blockchain stable*. Future Generation Computer Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.future.2019.05.019).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "saito-2019-how-make-digital",
  "type": "article-journal",
  "title": "How to make a digital currency on a blockchain stable",
  "author": [
    {
      "given": "Kenji",
      "family": "Saito"
    },
    {
      "given": "Mitsuru",
      "family": "Iwamura"
    }
  ],
  "container-title": "Future Generation Computer Systems",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1016/j.future.2019.05.019",
  "DOI": "10.1016/j.future.2019.05.019"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.future.2019.05.019`, arXiv `1801.06771`, OpenAlex `W2784570452`). Inspected registry bibliographic record, venue classification, and citation metadata (`86` recorded citations at verification). A verified local artifact (`application/pdf`, `1469820` bytes, SHA-256 `1b6bbc2fd9fdd5ea38fbc02ad50abdb1c7c9f79d36961b5e94e2096b6a9857c0`) and full registry metadata snapshot (SHA-256 `b21280c0943d469c3d41e6778a43bd5f47249ac5e2f7c9349af2fe7122d4ec71`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
