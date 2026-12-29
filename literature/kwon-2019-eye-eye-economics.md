---
title: "An Eye for an Eye: Economics of Retaliation in Mining Pools"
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
reference_key: "kwon-2019-eye-eye-economics"
---
# An Eye for an Eye: Economics of Retaliation in Mining Pools

This record registers and evaluates *An Eye for an Eye: Economics of Retaliation in Mining Pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kwon, Y., Kim, H., Yi, Y., & Kim, Y. (2019). *An Eye for an Eye: Economics of Retaliation in Mining Pools*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3318041.3355472).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kwon-2019-eye-eye-economics",
  "type": "paper-conference",
  "title": "An Eye for an Eye: Economics of Retaliation in Mining Pools",
  "author": [
    {
      "given": "Yujin",
      "family": "Kwon"
    },
    {
      "given": "Hyoungshick",
      "family": "Kim"
    },
    {
      "given": "Yung",
      "family": "Yi"
    },
    {
      "given": "Yongdae",
      "family": "Kim"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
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
  "URL": "https://doi.org/10.1145/3318041.3355472",
  "DOI": "10.1145/3318041.3355472"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3318041.3355472`, arXiv `1908.10781`, OpenAlex `W2981650629`). Inspected abstract and bibliographic scope (1051 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `6594003` bytes, SHA-256 `e27a180c3aba6f5580399a938fea74d9e06a9f8851bd1962a1d99bc78f347eca`) and full registry metadata snapshot (SHA-256 `ecfc9d3fde4b2d5435fc45d666cf52307349bc3818433425e0d54c35a46254df`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
