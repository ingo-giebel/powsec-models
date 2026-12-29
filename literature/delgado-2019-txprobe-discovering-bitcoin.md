---
title: "TxProbe: Discovering Bitcoin’s Network Topology Using Orphan Transactions"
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
reference_key: "delgado-2019-txprobe-discovering-bitcoin"
---
# TxProbe: Discovering Bitcoin’s Network Topology Using Orphan Transactions

This record registers and evaluates *TxProbe: Discovering Bitcoin’s Network Topology Using Orphan Transactions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Delgado-Segura, S., Bakshi, S., Pérez‐Solà, C., Litton, J., Pachulski, A., Miller, A. E., & Bhattacharjee, B. (2019). *TxProbe: Discovering Bitcoin’s Network Topology Using Orphan Transactions*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-030-32101-7_32).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "delgado-2019-txprobe-discovering-bitcoin",
  "type": "paper-conference",
  "title": "TxProbe: Discovering Bitcoin\u2019s Network Topology Using Orphan Transactions",
  "author": [
    {
      "given": "Sergi",
      "family": "Delgado-Segura"
    },
    {
      "given": "Surya",
      "family": "Bakshi"
    },
    {
      "given": "Cristina",
      "family": "P\u00e9rez\u2010Sol\u00e0"
    },
    {
      "given": "James",
      "family": "Litton"
    },
    {
      "given": "Andrew",
      "family": "Pachulski"
    },
    {
      "given": "Andrew E.",
      "family": "Miller"
    },
    {
      "given": "Bobby",
      "family": "Bhattacharjee"
    }
  ],
  "container-title": "Lecture notes in computer science",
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
  "URL": "https://doi.org/10.1007/978-3-030-32101-7_32",
  "DOI": "10.1007/978-3-030-32101-7_32"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-030-32101-7_32`, arXiv `1812.00942`, OpenAlex `W2903379271`). Inspected registry bibliographic record, venue classification, and citation metadata (`117` recorded citations at verification). A verified local artifact (`application/pdf`, `6707662` bytes, SHA-256 `e4472da7764ef2e229b9f3151873ff66c410378e5841b4c19b1a83568155e2da`) and full registry metadata snapshot (SHA-256 `c1ddf10e22b6a0f9417ce68f2bc3628609b5e9e3e742bc894277a2260af10752`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
