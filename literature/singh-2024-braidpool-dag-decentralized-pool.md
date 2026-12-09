---
title: "Braidpool: Decentralized Bitcoin Mining Pool Using a DAG Sharechain and Payment Channels"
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
reference_key: "singh-2024-braidpool-dag-decentralized-pool"
---
# Braidpool: Decentralized Bitcoin Mining Pool Using a DAG Sharechain and Payment Channels

This record registers and evaluates *Braidpool: Decentralized Bitcoin Mining Pool Using a DAG Sharechain and Payment Channels* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Singh, K. (2024). *Braidpool: Decentralized Bitcoin Mining Pool Using a DAG Sharechain and Payment Channels*. braidpool/braidpool Architecture Specification. Retrieved December 7, 2026, from [primary source](https://github.com/braidpool/braidpool/blob/main/docs/braidpool_spec.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "singh-2024-braidpool-dag-decentralized-pool",
  "type": "standard",
  "title": "Braidpool: Decentralized Bitcoin Mining Pool Using a DAG Sharechain and Payment Channels",
  "author": [
    {
      "given": "Kulpreet",
      "family": "Singh"
    }
  ],
  "container-title": "braidpool/braidpool Architecture Specification",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://github.com/braidpool/braidpool/blob/main/docs/braidpool_spec.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/braidpool/braidpool/blob/main/docs/braidpool_spec.md`). Inspected abstract and bibliographic scope (165 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `44436` bytes, SHA-256 `b7420936bae8719a15d1481df107afc8a31ce8e2cdaaa1ee180a3485d9edb3b9`) and full registry metadata snapshot (SHA-256 `f21afe3f0df08f5cecb9373d9e110a6079cea0b4f4700f0a03f0863ef61f9125`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `64/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `10/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: DAG-based sharechain and channelized payout architecture overcoming P2Pool block-interval variance and coinbase payout bloat for decentralized template construction. Source-specific methodological boundary: Draft decentralized mining-pool specification combining a DAG sharechain with payment-channel payouts; remains pre-production architecture without measurable 2023-2026 mainnet block share.
