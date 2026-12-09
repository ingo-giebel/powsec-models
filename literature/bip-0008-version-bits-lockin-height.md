---
title: "BIP 8: Version Bits with Lock-In by Height"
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
reference_key: "bip-0008-version-bits-lockin-height"
---
# BIP 8: Version Bits with Lock-In by Height

This record registers and evaluates *BIP 8: Version Bits with Lock-In by Height* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fry, S., & Dashjr, L. (2017). *BIP 8: Version Bits with Lock-In by Height*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0008.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0008-version-bits-lockin-height",
  "type": "standard",
  "title": "BIP 8: Version Bits with Lock-In by Height",
  "author": [
    {
      "given": "Shaolin",
      "family": "Fry"
    },
    {
      "given": "Luke",
      "family": "Dashjr"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0008.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0008.mediawiki`). Inspected abstract and bibliographic scope (116 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `18814` bytes, SHA-256 `e86abe98ea522c919377db46206fac2bbb34c007c67ddbb2f92bcab9d2d617a2`) and full registry metadata snapshot (SHA-256 `864dc09df3267d735898ec4db15e6c4c87bc9ae3750f8224527fb79c113c260f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Height-based soft-fork activation and mandatory-signaling lock-in variant bounding contentious governance scenarios. Source-specific methodological boundary: Normative soft-fork deployment state-machine specification introducing height-based activation and configurable lock-in-on-timeout (LOT); specifies deterministic block-header transition rules without predicting endogenous pool signaling or chain-split market valuation.
