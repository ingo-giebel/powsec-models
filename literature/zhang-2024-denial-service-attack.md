---
title: "A Denial-of-Service Attack Based on Selfish Mining and Sybil Attack in Blockchain Systems"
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
reference_key: "zhang-2024-denial-service-attack"
---
# A Denial-of-Service Attack Based on Selfish Mining and Sybil Attack in Blockchain Systems

This record registers and evaluates *A Denial-of-Service Attack Based on Selfish Mining and Sybil Attack in Blockchain Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, J., Zha, C., Zhang, Q., & Ma, S. (2024). *A Denial-of-Service Attack Based on Selfish Mining and Sybil Attack in Blockchain Systems*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2024.3499350).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2024-denial-service-attack",
  "type": "article-journal",
  "title": "A Denial-of-Service Attack Based on Selfish Mining and Sybil Attack in Blockchain Systems",
  "author": [
    {
      "given": "Jing",
      "family": "Zhang"
    },
    {
      "given": "Chunming",
      "family": "Zha"
    },
    {
      "given": "Qingbin",
      "family": "Zhang"
    },
    {
      "given": "Shaohua",
      "family": "Ma"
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
  "URL": "https://doi.org/10.1109/access.2024.3499350",
  "DOI": "10.1109/access.2024.3499350"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2024.3499350`, OpenAlex `W4404410834`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1067922` bytes, SHA-256 `32081405753241839b932c7a67a4c0ab3c645215f6c5596004d69b0e7a65c661`) and full registry metadata snapshot (SHA-256 `79e3bf1363feac65b546fa847ca18fc2f5143b840b93a8c3ccb0ccab9498d401`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
