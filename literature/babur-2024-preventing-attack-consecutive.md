---
title: "Preventing 51% Attack by Using Consecutive Block Limits in Bitcoin"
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
reference_key: "babur-2024-preventing-attack-consecutive"
---
# Preventing 51% Attack by Using Consecutive Block Limits in Bitcoin

This record registers and evaluates *Preventing 51% Attack by Using Consecutive Block Limits in Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Babur, S. M., Khan, S. U. R., Yang, J., Chen, Y., Ku, C. S., & Por, L. Y. (2024). *Preventing 51% Attack by Using Consecutive Block Limits in Bitcoin*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2024.3407521).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "babur-2024-preventing-attack-consecutive",
  "type": "article-journal",
  "title": "Preventing 51% Attack by Using Consecutive Block Limits in Bitcoin",
  "author": [
    {
      "given": "Sohail Mahmood",
      "family": "Babur"
    },
    {
      "given": "Shafiq Ur Rehman",
      "family": "Khan"
    },
    {
      "given": "Jing",
      "family": "Yang"
    },
    {
      "given": "Yen\u2010Lin",
      "family": "Chen"
    },
    {
      "given": "Chin Soon",
      "family": "Ku"
    },
    {
      "given": "Lip Yee",
      "family": "Por"
    }
  ],
  "container-title": "IEEE Access",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1109/access.2024.3407521",
  "DOI": "10.1109/access.2024.3407521"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2024.3407521`, OpenAlex `W4399168452`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `8331420` bytes, SHA-256 `a2d21dd1e8ade59999756bb1b64657498a8759e0b9fb679702bb220e83ba84af`) and full registry metadata snapshot (SHA-256 `a38d40268c8197b60cf99bef554368982abb5940de085f46bd5fad13b19aab67`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
