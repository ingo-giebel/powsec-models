---
title: "Personalized Difficulty Adjustment for Countering the Double-Spending Attack in Proof-of-Work Consensus Protocols"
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
reference_key: "chou-2018-personalized-difficulty-double"
---
# Personalized Difficulty Adjustment for Countering the Double-Spending Attack in Proof-of-Work Consensus Protocols

This record registers and evaluates *Personalized Difficulty Adjustment for Countering the Double-Spending Attack in Proof-of-Work Consensus Protocols* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chou, C., Lin, Y., Chen, R., Chang, H., Tu, I., & Liao, S. (2018). *Personalized Difficulty Adjustment for Countering the Double-Spending Attack in Proof-of-Work Consensus Protocols*. IEEE International Conference on Internet of Things (iThings) and IEEE Green Computing and Communications (GreenCom) and IEEE Cyber, Physical and Social Computing (CPSCom) and IEEE Smart Data (SmartData). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/cybermatics_2018.2018.00247).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chou-2018-personalized-difficulty-double",
  "type": "paper-conference",
  "title": "Personalized Difficulty Adjustment for Countering the Double-Spending Attack in Proof-of-Work Consensus Protocols",
  "author": [
    {
      "given": "Chi-Ning",
      "family": "Chou"
    },
    {
      "given": "Yujing",
      "family": "Lin"
    },
    {
      "given": "Ren",
      "family": "Chen"
    },
    {
      "given": "Hsiu-Yao",
      "family": "Chang"
    },
    {
      "given": "I\u2010Ping",
      "family": "Tu"
    },
    {
      "given": "Shih-Wei",
      "family": "Liao"
    }
  ],
  "container-title": "IEEE International Conference on Internet of Things (iThings) and IEEE Green Computing and Communications (GreenCom) and IEEE Cyber, Physical and Social Computing (CPSCom) and IEEE Smart Data (SmartData)",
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
  "URL": "https://doi.org/10.1109/cybermatics_2018.2018.00247",
  "DOI": "10.1109/cybermatics_2018.2018.00247"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/cybermatics_2018.2018.00247`, arXiv `1807.02933`, OpenAlex `W2870201890`). Inspected abstract and bibliographic scope (974 characters of registry abstract text; `15` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `294273` bytes, SHA-256 `16120b0d70f9c061a3d5c84f4ccff9d54dbe98fb38dcfcf436da3f0f102007ca`) and full registry metadata snapshot (SHA-256 `5a6fe42bc26108c58fc6aca39492f83871a25a41afff11c0ea31afc1305744c6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
