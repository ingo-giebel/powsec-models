---
title: "Bitcoin Core version 0.21.1 Release Notes: Taproot Speedy Trial Activation Parameters"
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
reference_key: "bitcoin-core-2021-v0211-taproot-speedy-trial"
---
# Bitcoin Core version 0.21.1 Release Notes: Taproot Speedy Trial Activation Parameters

This record registers and evaluates *Bitcoin Core version 0.21.1 Release Notes: Taproot Speedy Trial Activation Parameters* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bitcoin Core Developers (2021). *Bitcoin Core version 0.21.1 Release Notes: Taproot Speedy Trial Activation Parameters*. Bitcoin Core Repository (doc/release-notes/release-notes-0.21.1.md). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-0.21.1.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bitcoin-core-2021-v0211-taproot-speedy-trial",
  "type": "standard",
  "title": "Bitcoin Core version 0.21.1 Release Notes: Taproot Speedy Trial Activation Parameters",
  "author": [
    {
      "literal": "Bitcoin Core Developers"
    }
  ],
  "container-title": "Bitcoin Core Repository (doc/release-notes/release-notes-0.21.1.md)",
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
  "URL": "https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-0.21.1.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin Core` (canonical URL `https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-0.21.1.md`). Inspected abstract and bibliographic scope (190 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `8939` bytes, SHA-256 `d97670674ac3aa5b91749b27ee14a0afa26c3612268f6eccd5d0f5a85cdf0ec1`) and full registry metadata snapshot (SHA-256 `761b3d9cac988bdec81b43efff6ad52c070828a18720a1958454d770c84501ba`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Normative deployment record for Taproot Speedy Trial (modified BIP-9 with 1815/2016 = 90% MTP-bounded signaling window and 'min-activation-height = 709632', having no standalone BIP number). Source-specific methodological boundary: Normative reference-client release specification fixing mainnet Taproot Speedy Trial parameters (1815/2016 = 90% threshold, MTP window, November 2021 activation at height 709632); records deployed activation constants rather than general contentious-fork game dynamics.
