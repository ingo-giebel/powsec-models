---
title: "BIP 22: getblocktemplate - Fundamentals"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0022-getblocktemplate-fundamentals"
---
# BIP 22: getblocktemplate - Fundamentals

This record registers and evaluates *BIP 22: getblocktemplate - Fundamentals* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dashjr, L. (2012). *BIP 22: getblocktemplate - Fundamentals*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0022.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0022-getblocktemplate-fundamentals",
  "type": "standard",
  "title": "BIP 22: getblocktemplate - Fundamentals",
  "author": [
    {
      "given": "Luke",
      "family": "Dashjr"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals (bitcoin/bips)",
  "issued": {
    "date-parts": [
      [
        2012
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0022.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0022.mediawiki`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Bitcoin BIPs; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `12552` bytes, SHA-256 `6338d8e3602db6e55d62838fe1095fca37a461de34116c9eec86729ff128450b`) and full registry metadata snapshot (SHA-256 `c42717161a5745f584a42dcc3ff311e9f1c35925be0acd590c57f795335a08cd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Relevant to how a miner or pool obtains and negotiates a block template. Specific anchor note: Normative Bitcoin block-template RPC specification separating full-node transaction selection from hashing hardware; baseline against centralized Stratum V1 work assignment and Stratum V2 Job Declaration. Source-specific methodological boundary: Normative JSON-RPC block-template construction interface between bitcoind and external mining software; specifies protocol capability negotiation rather than actual operator template decentralization.
