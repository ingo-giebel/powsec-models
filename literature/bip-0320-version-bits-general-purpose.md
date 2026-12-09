---
title: "BIP 320: nVersion bits for general purpose use"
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
reference_key: "bip-0320-version-bits-general-purpose"
---
# BIP 320: nVersion bits for general purpose use

This record registers and evaluates *BIP 320: nVersion bits for general purpose use* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

BtcDrak (2018). *BIP 320: nVersion bits for general purpose use*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0320.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0320-version-bits-general-purpose",
  "type": "standard",
  "title": "BIP 320: nVersion bits for general purpose use",
  "author": [
    {
      "literal": "BtcDrak"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals (bitcoin/bips)",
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0320.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0320.mediawiki`). Inspected abstract and bibliographic scope (217 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `3588` bytes, SHA-256 `6ce82749971fab0db1e157726ff4eb62abe1bc6976ead2b327d99e6430be8227`) and full registry metadata snapshot (SHA-256 `f9b00fc1fa36b5fcc55121332cdd673ee1d569e2e217ae16de21cb80c2768644`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Defines the 16-bit block-header nVersion mask ('0x1fffe000') repurposed by overt ASICBoost version-rolling hardware (BIP-310), requiring careful bit-mask disambiguation when measuring on-chain BIP-9/BIP-110 signaling. Source-specific methodological boundary: Normative allocation reserving nVersion bits 13-28 (mask 0x1FFFE000) for general-purpose overt ASICBoost rolling; requires explicit bit-mask filtering when measuring soft-fork signaling on unallocated consensus version bits such as bit 4 (0x00000010).
