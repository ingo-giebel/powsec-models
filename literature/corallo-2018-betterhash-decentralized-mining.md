---
title: "BetterHash Mining Protocol Specification"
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
reference_key: "corallo-2018-betterhash-decentralized-mining"
---
# BetterHash Mining Protocol Specification

This record registers and evaluates *BetterHash Mining Protocol Specification* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Corallo, M. (2018). *BetterHash Mining Protocol Specification*. Draft Bitcoin Mining Protocol Specification. Retrieved December 7, 2026, from [primary source](https://github.com/TheBlueMatt/bips/blob/betterhash/bip-XXXX.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "corallo-2018-betterhash-decentralized-mining",
  "type": "standard",
  "title": "BetterHash Mining Protocol Specification",
  "author": [
    {
      "given": "Matt",
      "family": "Corallo"
    }
  ],
  "container-title": "Draft Bitcoin Mining Protocol Specification",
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
  "URL": "https://github.com/TheBlueMatt/bips/blob/betterhash/bip-XXXX.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/TheBlueMatt/bips/blob/betterhash/bip-XXXX.mediawiki`). Inspected abstract and bibliographic scope (188 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `85377` bytes, SHA-256 `a8aa09096dcc79d7cecbb5e265c40c575143970364ec90fed814825cdaa3de90`) and full registry metadata snapshot (SHA-256 `e4e55a50686b7c6ade5b291a7812d34cd5314a3d0825d0f567a25c125b5d42a9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `20/25`, coupled-model relevance `22/25`, citation authority `18/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Precursor decentralized work-construction protocol separating pool payout accounting from local full-node block-template construction; architectural ancestor to Stratum V2 Job Declaration. Source-specific methodological boundary: Decentralized pool-protocol specification separating work-template construction from payout accounting; superseded in industry standardization by Stratum V2 Job Declaration and carries no direct mainnet pool-share telemetry.
