---
title: "Timing Analysis for Inferring the Topology of the Bitcoin Peer-to-Peer Network"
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
reference_key: "neudecker-2016-timing-analysis-inferring"
---
# Timing Analysis for Inferring the Topology of the Bitcoin Peer-to-Peer Network

This record registers and evaluates *Timing Analysis for Inferring the Topology of the Bitcoin Peer-to-Peer Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Neudecker, T., Andelfinger, P., & Hartenstein, H. (2016). *Timing Analysis for Inferring the Topology of the Bitcoin Peer-to-Peer Network*. IEEE Smart World Congress and International Conferences on Ubiquitous Intelligence & Computing, Advanced and Trusted Computing, Scalable Computing and Communications, Cloud and Big Data Computing, Internet of People (SmartWorld/UIC/ATC/ScalCom/CBDCom/IoP). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/uic-atc-scalcom-cbdcom-iop-smartworld.2016.0070).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "neudecker-2016-timing-analysis-inferring",
  "type": "paper-conference",
  "title": "Timing Analysis for Inferring the Topology of the Bitcoin Peer-to-Peer Network",
  "author": [
    {
      "given": "Till",
      "family": "Neudecker"
    },
    {
      "given": "Philipp",
      "family": "Andelfinger"
    },
    {
      "given": "Hannes",
      "family": "Hartenstein"
    }
  ],
  "container-title": "IEEE Smart World Congress and International Conferences on Ubiquitous Intelligence & Computing, Advanced and Trusted Computing, Scalable Computing and Communications, Cloud and Big Data Computing, Internet of People (SmartWorld/UIC/ATC/ScalCom/CBDCom/IoP)",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1109/uic-atc-scalcom-cbdcom-iop-smartworld.2016.0070",
  "DOI": "10.1109/uic-atc-scalcom-cbdcom-iop-smartworld.2016.0070"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/uic-atc-scalcom-cbdcom-iop-smartworld.2016.0070`, OpenAlex `W2576824898`). Inspected abstract and bibliographic scope (1131 characters of registry abstract text; `130` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5f73ce79be1a2f6fc33e89bf0c5f6e4c11b26c7378681f0f5b47d44779f3363d`) are staged outside version control under gitignored `literature/downloads/metadata/neudecker-2016-timing-analysis-inferring.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
