---
title: "Proof-of-Stake Consensus Mechanisms for Future Blockchain Networks: Fundamentals, Applications and Opportunities"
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
reference_key: "nguyen-2019-proof-stake-consensus"
---
# Proof-of-Stake Consensus Mechanisms for Future Blockchain Networks: Fundamentals, Applications and Opportunities

This record registers and evaluates *Proof-of-Stake Consensus Mechanisms for Future Blockchain Networks: Fundamentals, Applications and Opportunities* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nguyen, C. T., Hoang, D. T., Nguyen, D. N., Niyato, D. T., Nguyen, H. T., & Dutkiewicz, E. (2019). *Proof-of-Stake Consensus Mechanisms for Future Blockchain Networks: Fundamentals, Applications and Opportunities*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2019.2925010).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nguyen-2019-proof-stake-consensus",
  "type": "article-journal",
  "title": "Proof-of-Stake Consensus Mechanisms for Future Blockchain Networks: Fundamentals, Applications and Opportunities",
  "author": [
    {
      "given": "Cong T.",
      "family": "Nguyen"
    },
    {
      "given": "Dinh Thai",
      "family": "Hoang"
    },
    {
      "given": "Diep Ngoc",
      "family": "Nguyen"
    },
    {
      "given": "Dusit Tao",
      "family": "Niyato"
    },
    {
      "given": "Huynh Tuong",
      "family": "Nguyen"
    },
    {
      "given": "Eryk",
      "family": "Dutkiewicz"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2019.2925010",
  "DOI": "10.1109/access.2019.2925010"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2019.2925010`, OpenAlex `W2954103930`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `710` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `8776707` bytes, SHA-256 `b9c76ac0049e5ec556cd5850af5cda25530a2359dadf30bcbfc1261d30150a6b`) and full registry metadata snapshot (SHA-256 `ccef679e81074a851c948dbbce1d262c60bfc46afb6064207eac83fac4bc93e2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
