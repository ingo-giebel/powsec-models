---
title: "ForkDec: Accurate Detection for Selfish Mining Attacks"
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
reference_key: "wang-2021-forkdec-accurate-detection"
---
# ForkDec: Accurate Detection for Selfish Mining Attacks

This record registers and evaluates *ForkDec: Accurate Detection for Selfish Mining Attacks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, Z., Lv, Q., Lu, Z., Wang, Y., & Yue, S. (2021). *ForkDec: Accurate Detection for Selfish Mining Attacks*. Security and Communication Networks. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1155/2021/5959698).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2021-forkdec-accurate-detection",
  "type": "article-journal",
  "title": "ForkDec: Accurate Detection for Selfish Mining Attacks",
  "author": [
    {
      "given": "Zhaojie",
      "family": "Wang"
    },
    {
      "given": "Qingzhe",
      "family": "Lv"
    },
    {
      "given": "Zhaobo",
      "family": "Lu"
    },
    {
      "given": "Yilei",
      "family": "Wang"
    },
    {
      "given": "Shengjie",
      "family": "Yue"
    }
  ],
  "container-title": "Security and Communication Networks",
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
  "URL": "https://doi.org/10.1155/2021/5959698",
  "DOI": "10.1155/2021/5959698"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1155/2021/5959698`, OpenAlex `W3217228670`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `36` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0ded5642c9f1b478d806988d2763908bb74129ac3e8d8a3ca7cab616f4d17f6c`) are staged outside version control under gitignored `literature/downloads/metadata/wang-2021-forkdec-accurate-detection.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
