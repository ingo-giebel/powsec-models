---
title: "Novel bribery mining attacks in the bitcoin system and the bribery miner's dilemma"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "hu-2023-novel-bribery-mining"
---
# Novel bribery mining attacks in the bitcoin system and the bribery miner's dilemma

This record registers and evaluates *Novel bribery mining attacks in the bitcoin system and the bribery miner's dilemma* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hu, J., Xu, C., Jiang, Z., & Cao, J. (2023). *Novel bribery mining attacks in the bitcoin system and the bribery miner's dilemma*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2305.07381), DOI [10.48550/arxiv.2305.07381](https://doi.org/10.48550/arxiv.2305.07381).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hu-2023-novel-bribery-mining",
  "type": "report",
  "title": "Novel bribery mining attacks in the bitcoin system and the bribery miner's dilemma",
  "author": [
    {
      "given": "Junjie",
      "family": "Hu"
    },
    {
      "given": "Chunxiang",
      "family": "Xu"
    },
    {
      "given": "Zhe",
      "family": "Jiang"
    },
    {
      "given": "Jiwu",
      "family": "Cao"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2305.07381",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://arxiv.org/abs/2305.07381",
  "DOI": "10.48550/arxiv.2305.07381"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2305.07381`, arXiv `2305.07381`). Inspected abstract and bibliographic scope (1195 characters of registry abstract text; `10` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `3393933` bytes, SHA-256 `8c0438949f2378e8f194e92f689228f2126b4c82f8aba6f4e37d22f22a477908`) and full registry metadata snapshot (SHA-256 `8cfeb90b1ed6501b997068175410fd41ccaffa28334961e4b77c1100150a9a50`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `15/25`, coupled-model relevance `24/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
