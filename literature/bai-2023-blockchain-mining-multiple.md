---
title: "Blockchain Mining With Multiple Selfish Miners"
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
reference_key: "bai-2023-blockchain-mining-multiple"
---
# Blockchain Mining With Multiple Selfish Miners

This record registers and evaluates *Blockchain Mining With Multiple Selfish Miners* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bai, Q., Xu, Y., Liu, N., & Wang, X. (2023). *Blockchain Mining With Multiple Selfish Miners*. IEEE Transactions on Information Forensics and Security. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tifs.2023.3275736).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bai-2023-blockchain-mining-multiple",
  "type": "article-journal",
  "title": "Blockchain Mining With Multiple Selfish Miners",
  "author": [
    {
      "given": "Qianlan",
      "family": "Bai"
    },
    {
      "given": "Yuedong",
      "family": "Xu"
    },
    {
      "given": "Nianyi",
      "family": "Liu"
    },
    {
      "given": "Xin",
      "family": "Wang"
    }
  ],
  "container-title": "IEEE Transactions on Information Forensics and Security",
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
  "URL": "https://doi.org/10.1109/tifs.2023.3275736",
  "DOI": "10.1109/tifs.2023.3275736"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tifs.2023.3275736`, arXiv `2112.10454`, OpenAlex `W4376479252`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `44` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4615568` bytes, SHA-256 `a50831eb3936cc2e1ce27367824624cbfb00f1b0666a22a80b2be228b1ce2474`) and full registry metadata snapshot (SHA-256 `41ad1dd3201044fb1731a86949fe543572599e42922a33f7302ffbaae19a38b5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
