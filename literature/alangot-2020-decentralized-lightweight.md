---
title: "Decentralized Lightweight Detection of Eclipse Attacks on Bitcoin Clients"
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
reference_key: "alangot-2020-decentralized-lightweight"
---
# Decentralized Lightweight Detection of Eclipse Attacks on Bitcoin Clients

This record registers and evaluates *Decentralized Lightweight Detection of Eclipse Attacks on Bitcoin Clients* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alangot, B., Reijsbergen, D., Venugopalan, S., & Szałachowski, P. (2020). *Decentralized Lightweight Detection of Eclipse Attacks on Bitcoin Clients*. IEEE International Conference on Blockchain (Blockchain). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/blockchain50366.2020.00049).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alangot-2020-decentralized-lightweight",
  "type": "paper-conference",
  "title": "Decentralized Lightweight Detection of Eclipse Attacks on Bitcoin Clients",
  "author": [
    {
      "given": "Bithin",
      "family": "Alangot"
    },
    {
      "given": "Dani\u00ebl",
      "family": "Reijsbergen"
    },
    {
      "given": "Sarad",
      "family": "Venugopalan"
    },
    {
      "given": "Pawe\u0142",
      "family": "Sza\u0142achowski"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain (Blockchain)",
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
  "URL": "https://doi.org/10.1109/blockchain50366.2020.00049",
  "DOI": "10.1109/blockchain50366.2020.00049"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/blockchain50366.2020.00049`, arXiv `2007.02287`, OpenAlex `W3040161669`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `37` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `855392` bytes, SHA-256 `a28c10d926f7ebe2d6eb36fafdbbfd6386db08bd798a21502bea0b03049e58f1`) and full registry metadata snapshot (SHA-256 `1f4113e642878b3f51a74e863551013284bd8bd6c01d520fa230ce0252c4206a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
