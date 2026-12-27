---
title: "A survey on blockchain systems: Attacks, defenses, and privacy preservation"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "chen-2021-survey-blockchain-systems"
---
# A survey on blockchain systems: Attacks, defenses, and privacy preservation

This record registers and evaluates *A survey on blockchain systems: Attacks, defenses, and privacy preservation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, Y., Chen, H., Zhang, Y. A., Han, M., Siddula, M., & Cai, Z. (2021). *A survey on blockchain systems: Attacks, defenses, and privacy preservation*. High-Confidence Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.hcc.2021.100048).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2021-survey-blockchain-systems",
  "type": "article-journal",
  "title": "A survey on blockchain systems: Attacks, defenses, and privacy preservation",
  "author": [
    {
      "given": "Yourong",
      "family": "Chen"
    },
    {
      "given": "Hao",
      "family": "Chen"
    },
    {
      "given": "Yang An",
      "family": "Zhang"
    },
    {
      "given": "Meng",
      "family": "Han"
    },
    {
      "given": "Madhuri",
      "family": "Siddula"
    },
    {
      "given": "Zhipeng",
      "family": "Cai"
    }
  ],
  "container-title": "High-Confidence Computing",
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
  "URL": "https://doi.org/10.1016/j.hcc.2021.100048",
  "DOI": "10.1016/j.hcc.2021.100048"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.hcc.2021.100048`, OpenAlex `W4200397686`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `151` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b4022ede1c98d2f6486451d92e033d0955e85b96de5aba7e4257e4e1df0f9f3d`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2021-survey-blockchain-systems.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `21/25`, coupled-model relevance `24/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
