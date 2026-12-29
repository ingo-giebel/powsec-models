---
title: "Measuring Decentralization in Bitcoin and Ethereum using Multiple Metrics and Granularities"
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
reference_key: "lin-2021-measuring-decentralization"
---
# Measuring Decentralization in Bitcoin and Ethereum using Multiple Metrics and Granularities

This record registers and evaluates *Measuring Decentralization in Bitcoin and Ethereum using Multiple Metrics and Granularities* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lin, Q., Li, C., Zhao, X., & Chen, X. (2021). *Measuring Decentralization in Bitcoin and Ethereum using Multiple Metrics and Granularities*. IEEE International Conference on Data Engineering Workshops (ICDEW). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icdew53142.2021.00022).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lin-2021-measuring-decentralization",
  "type": "paper-conference",
  "title": "Measuring Decentralization in Bitcoin and Ethereum using Multiple Metrics and Granularities",
  "author": [
    {
      "given": "Qinwei",
      "family": "Lin"
    },
    {
      "given": "Chao",
      "family": "Li"
    },
    {
      "given": "Xifeng",
      "family": "Zhao"
    },
    {
      "given": "Xianhai",
      "family": "Chen"
    }
  ],
  "container-title": "IEEE International Conference on Data Engineering Workshops (ICDEW)",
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
  "URL": "https://doi.org/10.1109/icdew53142.2021.00022",
  "DOI": "10.1109/icdew53142.2021.00022"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icdew53142.2021.00022`, arXiv `2101.10699`, OpenAlex `W3170841198`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `111` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1946670` bytes, SHA-256 `403d467c6c7c90f52972bba8e56164ce477597f46b0ca4f61027ae2f437db8c8`) and full registry metadata snapshot (SHA-256 `070e296e946ac15f9c3b81412ebea6c72e63bea46bf9b785fb9781483fadf278`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
