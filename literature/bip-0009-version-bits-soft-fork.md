---
title: "BIP 9: Version Bits with Timeout and Delay"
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
reference_key: "bip-0009-version-bits-soft-fork"
---
# BIP 9: Version Bits with Timeout and Delay

This record registers and evaluates *BIP 9: Version Bits with Timeout and Delay* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wuille, P., Todd, P., Maxwell, G., & Russell, R. (2015). *BIP 9: Version Bits with Timeout and Delay*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0009.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0009-version-bits-soft-fork",
  "type": "standard",
  "title": "BIP 9: Version Bits with Timeout and Delay",
  "author": [
    {
      "given": "Pieter",
      "family": "Wuille"
    },
    {
      "given": "Peter",
      "family": "Todd"
    },
    {
      "given": "Greg",
      "family": "Maxwell"
    },
    {
      "given": "Rusty",
      "family": "Russell"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0009.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0009.mediawiki`). Inspected abstract and bibliographic scope (117 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `14058` bytes, SHA-256 `0ffa7b1ad84e1f32c7499d8a8756721c737037cbc91c825d05d11640ed5fedda`) and full registry metadata snapshot (SHA-256 `e3d070f2c8e0fc76cfcd2e04036cc9658692bd2cd5bfed999821e8e14f205642`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Normative 2016-block retarget-window state machine (STARTED, LOCKED-IN, ACTIVE, FAILED) modeled directly in Engine 3. Source-specific methodological boundary: Normative 2016-block version-bits deployment state-machine specification (top bits 001, MTP starttime/timeout, retarget-aligned lock-in threshold); defines consensus transition rules rather than strategic miner adoption or economic fork resolution.
