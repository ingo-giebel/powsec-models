---
title: "BIP 91: Reduced threshold Segwit MASF"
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
reference_key: "bip-0091-reduced-threshold-segwit-masf"
---
# BIP 91: Reduced threshold Segwit MASF

This record registers and evaluates *BIP 91: Reduced threshold Segwit MASF* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hilliard, J. (2017). *BIP 91: Reduced threshold Segwit MASF*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0091.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0091-reduced-threshold-segwit-masf",
  "type": "standard",
  "title": "BIP 91: Reduced threshold Segwit MASF",
  "author": [
    {
      "given": "James",
      "family": "Hilliard"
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0091.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0091.mediawiki`). Inspected abstract and bibliographic scope (214 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `6634` bytes, SHA-256 `4f28735675d118cbdf49c995bdc373d737d754c266561bc08f3b4e2ee1b0ed91`) and full registry metadata snapshot (SHA-256 `77a38642d19ae43067c3586cb640a26a90d822d1a7283d2b1ed2e1004376b871`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Historical 269/336 (80%) reduced-window miner-activated soft-fork coordination mechanism that orphan-enforced SegWit bit-1 signaling ahead of the August 1, 2017 BIP-148 UASF deadline; key governance game precedent. Source-specific methodological boundary: Normative 336-block (269/336 = 80%) miner-activated soft-fork coordination overlay used to orphan non-BIP-141 blocks ahead of BIP-148; represents an ad-hoc two-bit signaling mechanism distinct from standard 2016-block BIP-8/BIP-9 deployments.
