---
title: "Stratum V2 Protocol Specification: Template Distribution Subprotocol"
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
reference_key: "stratum-v2-template-distribution-spec"
---
# Stratum V2 Protocol Specification: Template Distribution Subprotocol

This record registers and evaluates *Stratum V2 Protocol Specification: Template Distribution Subprotocol* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Stratum V2 Reference Implementation Working Group (2023). *Stratum V2 Protocol Specification: Template Distribution Subprotocol*. Stratum Protocol Technical Specification. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/stratum-mining/sv2-spec/main/07-Template-Distribution-Protocol.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "stratum-v2-template-distribution-spec",
  "type": "standard",
  "title": "Stratum V2 Protocol Specification: Template Distribution Subprotocol",
  "author": [
    {
      "literal": "Stratum V2 Reference Implementation Working Group"
    }
  ],
  "container-title": "Stratum Protocol Technical Specification",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://raw.githubusercontent.com/stratum-mining/sv2-spec/main/07-Template-Distribution-Protocol.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/stratum-mining/sv2-spec/main/07-Template-Distribution-Protocol.md`). Inspected abstract and bibliographic scope (121 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `23064` bytes, SHA-256 `7b233e59e5f3619cb8a9c258ff609e126ab59f4e8ebe627746534b8bc3e5081f`) and full registry metadata snapshot (SHA-256 `0cf95b2c01dd66c106738ce326b5c13e7fc205c17f4d2b20a3b5f6c34a924682`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Defines decentralized Bitcoin Core node-to-miner block-template streaming modeled by the sv2-adoption-fraction parameter. Source-specific methodological boundary: Normative Stratum V2 Template Distribution subprotocol specification streaming validated block templates from a local Bitcoin node; requires paired Job Declaration adoption to disperse pool-level censorship or soft-fork signaling power.
