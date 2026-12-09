---
title: "BIP 148: Mandatory activation of segwit deployment"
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
reference_key: "bip-0148-mandatory-activation-segwit-uasf"
---
# BIP 148: Mandatory activation of segwit deployment

This record registers and evaluates *BIP 148: Mandatory activation of segwit deployment* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shaolin Fry (2017). *BIP 148: Mandatory activation of segwit deployment*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0148.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0148-mandatory-activation-segwit-uasf",
  "type": "standard",
  "title": "BIP 148: Mandatory activation of segwit deployment",
  "author": [
    {
      "literal": "Shaolin Fry"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals (bitcoin/bips)",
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0148.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0148.mediawiki`). Inspected abstract and bibliographic scope (177 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `4224` bytes, SHA-256 `bcea0adbdec3456dd361684f1d01ce6fd9e9b9d06dbed9723e827ed62346889a`) and full registry metadata snapshot (SHA-256 `8885eb485a057368adf6c2a16040695c92feae1cfb7944febcd3e39251a08779`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Canonical 2017 User-Activated Soft Fork (UASF) flag-day orphan-enforcement specification; empirical anchor for Engine 3 economic-node vs. hashpower signaling threshold dynamics. Source-specific methodological boundary: Normative user-activated soft-fork specification mandating rejection of non-signaling blocks after a flag date regardless of prior hashrate share; specifies client-enforced chain-split validity rules rather than equilibrium hashpower coordination.
