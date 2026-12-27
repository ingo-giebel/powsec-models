---
title: "A Platform-Free Proof of Federated Learning Consensus Mechanism for Sustainable Blockchains"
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
reference_key: "wang-2022-platform-free-proof"
---
# A Platform-Free Proof of Federated Learning Consensus Mechanism for Sustainable Blockchains

This record registers and evaluates *A Platform-Free Proof of Federated Learning Consensus Mechanism for Sustainable Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, Y., Peng, H., Su, Z., Luan, T. H., Benslimane, A., & Wu, Y. (2022). *A Platform-Free Proof of Federated Learning Consensus Mechanism for Sustainable Blockchains*. IEEE Journal on Selected Areas in Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/jsac.2022.3213347).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2022-platform-free-proof",
  "type": "article-journal",
  "title": "A Platform-Free Proof of Federated Learning Consensus Mechanism for Sustainable Blockchains",
  "author": [
    {
      "given": "Yuntao",
      "family": "Wang"
    },
    {
      "given": "Haixia",
      "family": "Peng"
    },
    {
      "given": "Zhou",
      "family": "Su"
    },
    {
      "given": "Tom H.",
      "family": "Luan"
    },
    {
      "given": "Abderrahim",
      "family": "Benslimane"
    },
    {
      "given": "Yuan",
      "family": "Wu"
    }
  ],
  "container-title": "IEEE Journal on Selected Areas in Communications",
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
  "URL": "https://doi.org/10.1109/jsac.2022.3213347",
  "DOI": "10.1109/jsac.2022.3213347"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/jsac.2022.3213347`, arXiv `2208.12046`, OpenAlex `W4307926598`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `117` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3226805` bytes, SHA-256 `dd1723d8364fa0660f4f9f08bae654b8d6f57b5a33beb590a73a63f2bba1dbb5`) and full registry metadata snapshot (SHA-256 `ae689a7db64589a9de5f25d97242859ffdf302bca229e6475dd86a2f2f0b0ec1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
