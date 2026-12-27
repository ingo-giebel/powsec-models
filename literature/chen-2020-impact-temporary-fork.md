---
title: "Impact of Temporary Fork on the Evolution of Mining Pools in Blockchain Networks: An Evolutionary Game Analysis"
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
reference_key: "chen-2020-impact-temporary-fork"
---
# Impact of Temporary Fork on the Evolution of Mining Pools in Blockchain Networks: An Evolutionary Game Analysis

This record registers and evaluates *Impact of Temporary Fork on the Evolution of Mining Pools in Blockchain Networks: An Evolutionary Game Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, C., Chen, X., Yu, J., Wu, W., & Wu, D. (2020). *Impact of Temporary Fork on the Evolution of Mining Pools in Blockchain Networks: An Evolutionary Game Analysis*. IEEE Transactions on Network Science and Engineering. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tnse.2020.3038943).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2020-impact-temporary-fork",
  "type": "article-journal",
  "title": "Impact of Temporary Fork on the Evolution of Mining Pools in Blockchain Networks: An Evolutionary Game Analysis",
  "author": [
    {
      "given": "Canhui",
      "family": "Chen"
    },
    {
      "given": "Xu",
      "family": "Chen"
    },
    {
      "given": "Jiangshan",
      "family": "Yu"
    },
    {
      "given": "Weigang",
      "family": "Wu"
    },
    {
      "given": "Di",
      "family": "Wu"
    }
  ],
  "container-title": "IEEE Transactions on Network Science and Engineering",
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
  "URL": "https://doi.org/10.1109/tnse.2020.3038943",
  "DOI": "10.1109/tnse.2020.3038943"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tnse.2020.3038943`, arXiv `2011.07238`, OpenAlex `W3098665622`). Inspected abstract and bibliographic scope (1087 characters of registry abstract text; `53` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1811300` bytes, SHA-256 `750fa4ced32d80d861cfb45d73f3f7d8923ea270b0e5a9411cb29d15ee1611fc`) and full registry metadata snapshot (SHA-256 `6616a17530b69ff193f1cae0b11c16b6b2a2355782cfa4841cf80c68bd676c81`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
