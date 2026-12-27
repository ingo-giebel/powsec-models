---
title: "A Survey of State-of-the-Art on Blockchains: Theories, Modelings, and Tools"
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
reference_key: "huang-2021-survey-state-art"
---
# A Survey of State-of-the-Art on Blockchains: Theories, Modelings, and Tools

This record registers and evaluates *A Survey of State-of-the-Art on Blockchains: Theories, Modelings, and Tools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, H., Kong, W., Zhou, S., Zheng, Z., & Guo, S. (2021). *A Survey of State-of-the-Art on Blockchains: Theories, Modelings, and Tools*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3441692).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2021-survey-state-art",
  "type": "article-journal",
  "title": "A Survey of State-of-the-Art on Blockchains: Theories, Modelings, and Tools",
  "author": [
    {
      "given": "Huawei",
      "family": "Huang"
    },
    {
      "given": "Wei",
      "family": "Kong"
    },
    {
      "given": "Sicong",
      "family": "Zhou"
    },
    {
      "given": "Zibin",
      "family": "Zheng"
    },
    {
      "given": "Song",
      "family": "Guo"
    }
  ],
  "container-title": "ACM Computing Surveys",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3441692",
  "DOI": "10.1145/3441692"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3441692`, arXiv `2007.03520`, OpenAlex `W3138166792`). Inspected abstract and bibliographic scope (1142 characters of registry abstract text; `202` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1296881` bytes, SHA-256 `cc2eed5a64cf8592fb149b14ed32effe0048395485799b8e617c41b13394c13a`) and full registry metadata snapshot (SHA-256 `935868258a1b79f0cf9f4fa07cdc68c72aaea01f8a66297cb9f086a730f7da73`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
