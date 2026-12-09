---
title: "BIP 343: Mandatory activation of taproot deployment"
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
reference_key: "bip-0343-mandatory-activation-taproot"
---
# BIP 343: Mandatory activation of taproot deployment

This record registers and evaluates *BIP 343: Mandatory activation of taproot deployment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shinobius, & Folkson, M. (2021). *BIP 343: Mandatory activation of taproot deployment*. Bitcoin Improvement Proposals (bitcoin/bips, Status: Closed). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0343.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0343-mandatory-activation-taproot",
  "type": "standard",
  "title": "BIP 343: Mandatory activation of taproot deployment",
  "author": [
    {
      "literal": "Shinobius"
    },
    {
      "given": "Michael",
      "family": "Folkson"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals (bitcoin/bips, Status: Closed)",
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0343.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0343.mediawiki`). Inspected abstract and bibliographic scope (161 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `4447` bytes, SHA-256 `a30b399b87eacec67561bd49d16371d64c40d9e86d140b9f2bb994941bacde3a`) and full registry metadata snapshot (SHA-256 `fc60ddedb1aa3d0bcd460f1869c62141c88a9abd4e82b2aa38cb46993c9ba260`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Closed Taproot flag-day LOT=true proposal superseded by Bitcoin Core v0.21.1 Speedy Trial lock-in; historical comparator alongside Closed BIP-110 ('2026-08-10'). Source-specific methodological boundary: Normative LOT=true BIP-8 Taproot activation proposal superseded on mainnet by Bitcoin Core v0.21.1 Speedy Trial lock-in; documents alternative mandatory-signaling governance mechanics rather than deployed mainnet consensus rules.
