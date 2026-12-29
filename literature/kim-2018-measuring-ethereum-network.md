---
title: "Measuring Ethereum Network Peers"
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
reference_key: "kim-2018-measuring-ethereum-network"
---
# Measuring Ethereum Network Peers

This record registers and evaluates *Measuring Ethereum Network Peers* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kim, S. K., Ma, Z., Murali, S., Mason, J., Miller, A. E., & Bailey, M. (2018). *Measuring Ethereum Network Peers*. ACM Internet Measurement Conference (IMC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3278532.3278542).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kim-2018-measuring-ethereum-network",
  "type": "paper-conference",
  "title": "Measuring Ethereum Network Peers",
  "author": [
    {
      "given": "Seoung Kyun",
      "family": "Kim"
    },
    {
      "given": "Zane",
      "family": "Ma"
    },
    {
      "given": "Siddharth",
      "family": "Murali"
    },
    {
      "given": "Joshua",
      "family": "Mason"
    },
    {
      "given": "Andrew E.",
      "family": "Miller"
    },
    {
      "given": "Michael",
      "family": "Bailey"
    }
  ],
  "container-title": "ACM Internet Measurement Conference (IMC)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1145/3278532.3278542",
  "DOI": "10.1145/3278532.3278542"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3278532.3278542`, OpenAlex `W2902629989`). Inspected abstract and bibliographic scope (1183 characters of registry abstract text; `209` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `30b6e7611955424eb9c3c1475eac5d8d970dfcec579244b3b07cad6c6f23d44b`) are staged outside version control under gitignored `literature/downloads/metadata/kim-2018-measuring-ethereum-network.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
