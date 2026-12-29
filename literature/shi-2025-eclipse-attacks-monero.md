---
title: "Eclipse Attacks on Monero's Peer-to-Peer Network"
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
reference_key: "shi-2025-eclipse-attacks-monero"
---
# Eclipse Attacks on Monero's Peer-to-Peer Network

This record registers and evaluates *Eclipse Attacks on Monero's Peer-to-Peer Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shi, R., Peng, Z., Lan, L., Ge, Y., Liu, P., Wang, Q., & Wang, J. (2025). *Eclipse Attacks on Monero's Peer-to-Peer Network*. Network and Distributed System Security Symposium. Retrieved December 7, 2026, from [primary source](https://doi.org/10.14722/ndss.2025.240095).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shi-2025-eclipse-attacks-monero",
  "type": "paper-conference",
  "title": "Eclipse Attacks on Monero's Peer-to-Peer Network",
  "author": [
    {
      "given": "Ruisheng",
      "family": "Shi"
    },
    {
      "given": "Zhiyuan",
      "family": "Peng"
    },
    {
      "given": "Lina",
      "family": "Lan"
    },
    {
      "given": "Yulian",
      "family": "Ge"
    },
    {
      "given": "Peng",
      "family": "Liu"
    },
    {
      "given": "Qin",
      "family": "Wang"
    },
    {
      "given": "Juan",
      "family": "Wang"
    }
  ],
  "container-title": "Network and Distributed System Security Symposium",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.14722/ndss.2025.240095",
  "DOI": "10.14722/ndss.2025.240095"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.14722/ndss.2025.240095`, OpenAlex `W4408750122`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `19` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `bb853a74f3352ea0bd48d4a39ed254e9dcaab3f0233e69d719a89047dd16958d`) are staged outside version control under gitignored `literature/downloads/metadata/shi-2025-eclipse-attacks-monero.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
