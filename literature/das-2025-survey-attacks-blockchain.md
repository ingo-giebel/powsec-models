---
title: "A Survey of Attacks on Blockchain Systems Using a Layer-based Approach"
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
reference_key: "das-2025-survey-attacks-blockchain"
---
# A Survey of Attacks on Blockchain Systems Using a Layer-based Approach

This record registers and evaluates *A Survey of Attacks on Blockchain Systems Using a Layer-based Approach* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Das, J., Tasin, S. A. A., Rabbi, M. F., & Ferdous, M. S. (2025). *A Survey of Attacks on Blockchain Systems Using a Layer-based Approach*. Computer Networks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.comnet.2025.111274).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "das-2025-survey-attacks-blockchain",
  "type": "article-journal",
  "title": "A Survey of Attacks on Blockchain Systems Using a Layer-based Approach",
  "author": [
    {
      "given": "Joydip",
      "family": "Das"
    },
    {
      "given": "Syed Ashraf Al",
      "family": "Tasin"
    },
    {
      "given": "Md. Forhad",
      "family": "Rabbi"
    },
    {
      "given": "Md Sadek",
      "family": "Ferdous"
    }
  ],
  "container-title": "Computer Networks",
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
  "URL": "https://doi.org/10.1016/j.comnet.2025.111274",
  "DOI": "10.1016/j.comnet.2025.111274"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.comnet.2025.111274`, arXiv `2409.10109`, OpenAlex `W4409432040`). Inspected registry bibliographic record, venue classification, and citation metadata (`10` recorded citations at verification). A verified local artifact (`application/pdf`, `3504785` bytes, SHA-256 `84fb00f475ba4514f47124f76318c85c50235cefaacc4f073b70ccd856acc295`) and full registry metadata snapshot (SHA-256 `1700040738bbfab4717583feec2fd16b0b7caea647bf7f18cb95fd52e7e48bb0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
