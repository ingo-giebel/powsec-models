---
title: "AToM: Active topology monitoring for the bitcoin peer-to-peer network"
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
reference_key: "franzoni-2021-atom-active-topology"
---
# AToM: Active topology monitoring for the bitcoin peer-to-peer network

This record registers and evaluates *AToM: Active topology monitoring for the bitcoin peer-to-peer network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Franzoni, F., Salleras, X., & Daza, V. (2021). *AToM: Active topology monitoring for the bitcoin peer-to-peer network*. Peer-to-Peer Networking and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s12083-021-01201-7).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "franzoni-2021-atom-active-topology",
  "type": "article-journal",
  "title": "AToM: Active topology monitoring for the bitcoin peer-to-peer network",
  "author": [
    {
      "given": "Federico",
      "family": "Franzoni"
    },
    {
      "given": "Xavier",
      "family": "Salleras"
    },
    {
      "given": "Vanesa",
      "family": "Daza"
    }
  ],
  "container-title": "Peer-to-Peer Networking and Applications",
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
  "URL": "https://doi.org/10.1007/s12083-021-01201-7",
  "DOI": "10.1007/s12083-021-01201-7"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s12083-021-01201-7`, arXiv `2107.12912`, OpenAlex `W3183232452`). Inspected abstract and bibliographic scope (1132 characters of registry abstract text; `20` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1293902` bytes, SHA-256 `addfb5c2caa80cf3164e9b79aa6b1de7fdcc36d77b68aaeaec3011d8a8326526`) and full registry metadata snapshot (SHA-256 `b8ecb13081049bc801744670b6fd5291795f8f460074d5faf1130bc2a45c7a83`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
