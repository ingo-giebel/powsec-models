---
title: "Measurement and Analysis of the Bitcoin Networks: A View from Mining Pools"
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
reference_key: "wang-2020-measurement-analysis-bitcoin"
---
# Measurement and Analysis of the Bitcoin Networks: A View from Mining Pools

This record registers and evaluates *Measurement and Analysis of the Bitcoin Networks: A View from Mining Pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, C., Chu, X., & Qin, Y. (2020). *Measurement and Analysis of the Bitcoin Networks: A View from Mining Pools*. International Conference on Big Data Computing and Communications (BigCom). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/bigcom51056.2020.00032).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2020-measurement-analysis-bitcoin",
  "type": "paper-conference",
  "title": "Measurement and Analysis of the Bitcoin Networks: A View from Mining Pools",
  "author": [
    {
      "given": "Canhui",
      "family": "Wang"
    },
    {
      "given": "Xiaowen",
      "family": "Chu"
    },
    {
      "given": "Yang",
      "family": "Qin"
    }
  ],
  "container-title": "International Conference on Big Data Computing and Communications (BigCom)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1109/bigcom51056.2020.00032",
  "DOI": "10.1109/bigcom51056.2020.00032"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/bigcom51056.2020.00032`, arXiv `1902.07549`, OpenAlex `W3047886495`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `79` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2367098` bytes, SHA-256 `27d1a76c88f83e6f0a9bd8d21072d2b89d0965c13d422da2835fe28941e796c7`) and full registry metadata snapshot (SHA-256 `831573256e9bc3f48d47ac6dd0f62a3ab2eb5b0f07527160eb6d8cb1ba89f3a6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
