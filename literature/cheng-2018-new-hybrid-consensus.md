---
title: "A New Hybrid Consensus Protocol: Deterministic Proof Of Work"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "cheng-2018-new-hybrid-consensus"
---
# A New Hybrid Consensus Protocol: Deterministic Proof Of Work

This record registers and evaluates *A New Hybrid Consensus Protocol: Deterministic Proof Of Work* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Cheng, Z., Wu, G., Wu, H., Zhao, M., Zhao, L., & Cai, Q. (2018). *A New Hybrid Consensus Protocol: Deterministic Proof Of Work*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.1808.04142).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "cheng-2018-new-hybrid-consensus",
  "type": "report",
  "title": "A New Hybrid Consensus Protocol: Deterministic Proof Of Work",
  "author": [
    {
      "given": "Zhuan",
      "family": "Cheng"
    },
    {
      "given": "Gang",
      "family": "Wu"
    },
    {
      "given": "Hao",
      "family": "Wu"
    },
    {
      "given": "Muxing",
      "family": "Zhao"
    },
    {
      "given": "Liang",
      "family": "Zhao"
    },
    {
      "given": "Qingfeng",
      "family": "Cai"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.1808.04142",
  "DOI": "10.48550/arxiv.1808.04142"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.1808.04142`, arXiv `1808.04142`, OpenAlex `W2886833521`). Inspected abstract and bibliographic scope (1020 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1284721` bytes, SHA-256 `930d82660ee5e8e251d176c7936f6030c965ecb525b6c72ee47eb1d89328bb59`) and full registry metadata snapshot (SHA-256 `4f5b583fd29d6b42f4738bbe7e12a1d49c791ec70c82fa2eb41f961ff17e1287`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
