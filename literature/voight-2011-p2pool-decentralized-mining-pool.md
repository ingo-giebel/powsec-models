---
title: "P2Pool: Decentralized Peer-to-Peer Bitcoin Mining Pool Sharechain Architecture"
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
reference_key: "voight-2011-p2pool-decentralized-mining-pool"
---
# P2Pool: Decentralized Peer-to-Peer Bitcoin Mining Pool Sharechain Architecture

This record registers and evaluates *P2Pool: Decentralized Peer-to-Peer Bitcoin Mining Pool Sharechain Architecture* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Voight, F. (2011). *P2Pool: Decentralized Peer-to-Peer Bitcoin Mining Pool Sharechain Architecture*. p2pool/p2pool Open-Source Protocol Specification. Retrieved December 7, 2026, from [primary source](https://github.com/p2pool/p2pool).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "voight-2011-p2pool-decentralized-mining-pool",
  "type": "standard",
  "title": "P2Pool: Decentralized Peer-to-Peer Bitcoin Mining Pool Sharechain Architecture",
  "author": [
    {
      "given": "Forrest",
      "family": "Voight"
    }
  ],
  "container-title": "p2pool/p2pool Open-Source Protocol Specification",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://github.com/p2pool/p2pool"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/p2pool/p2pool`). Inspected abstract and bibliographic scope (172 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `3229` bytes, SHA-256 `d4d3504fb6f4af19b05bfcfc9cd92cd5d0d633abe598eaee30fc13be5d5034c1`) and full registry metadata snapshot (SHA-256 `36398da8a6f16f8927314702353a031c7e67501236f9b15233b5a60908346c3a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `20/25`, coupled-model relevance `23/25`, citation authority `18/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: First peer-to-peer PPLNS sharechain pool eliminating custodial operator control; benchmark illustrating coinbase-output scaling limits in non-custodial decentralized pools. Source-specific methodological boundary: Decentralized sharechain pool architecture specification (P2Pool); incurs share-propagation and payout-variance friction at high mainnet difficulty, accounting for negligible 2023-2026 mainnet share.
