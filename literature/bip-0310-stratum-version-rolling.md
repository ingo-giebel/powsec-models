---
title: "BIP 310: Stratum Protocol Extensions for Version Rolling"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0310-stratum-version-rolling"
---
# BIP 310: Stratum Protocol Extensions for Version Rolling

This record registers and evaluates *BIP 310: Stratum Protocol Extensions for Version Rolling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Moravec, P., & Capek, J. (2018). *BIP 310: Stratum Protocol Extensions for Version Rolling*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0310.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0310-stratum-version-rolling",
  "type": "standard",
  "title": "BIP 310: Stratum Protocol Extensions for Version Rolling",
  "author": [
    {
      "given": "Pavel",
      "family": "Moravec"
    },
    {
      "given": "Jan",
      "family": "Capek"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0310.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0310.mediawiki`). Inspected abstract and bibliographic scope (108 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `12090` bytes, SHA-256 `f130a8f0235e3ff5a1c8780eec4ff45e7dd9206ad90dcd5546468f109fa33103`) and full registry metadata snapshot (SHA-256 `6ea914a31c69ba0a759f0ecd2f57dc4bbf3c4b122fd902194af5d25bbc6cb5da`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Documents ASIC overt nVersion bit rolling interactions with BIP-9 soft-fork signaling bits under Stratum V1. Source-specific methodological boundary: Hardware/pool Stratum v1 extension negotiating overt nVersion bit-mask rolling for ASICBoost; defines miner-pool bit negotiation without altering consensus soft-fork activation masks.
