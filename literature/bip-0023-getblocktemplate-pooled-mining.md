---
title: "BIP 23: getblocktemplate - Pooled Mining"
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
reference_key: "bip-0023-getblocktemplate-pooled-mining"
---
# BIP 23: getblocktemplate - Pooled Mining

This record registers and evaluates *BIP 23: getblocktemplate - Pooled Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Dashjr, L. (2012). *BIP 23: getblocktemplate - Pooled Mining*. Bitcoin Improvement Proposals (bitcoin/bips). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bips/blob/master/bip-0023.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0023-getblocktemplate-pooled-mining",
  "type": "standard",
  "title": "BIP 23: getblocktemplate - Pooled Mining",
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
  "URL": "https://github.com/bitcoin/bips/blob/master/bip-0023.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin BIPs` (canonical URL `https://github.com/bitcoin/bips/blob/master/bip-0023.mediawiki`). Inspected abstract and bibliographic scope (204 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `13828` bytes, SHA-256 `31eba1eca15137cc60f5012b05394be87b2f666b50f8012b04f3d3dce4422ae6`) and full registry metadata snapshot (SHA-256 `843476dc94910eb8f1fc11e1f730adc348bb27fdd77eee5efbe091778a2f791e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Pooled-mining extensions to getblocktemplate including server-side mutation permissions and version-bit proposal negotiation ('vbrequired', 'vbavailable') referenced by BIP-9 and BIP-110 ('reduced-data'). Source-specific methodological boundary: Normative pooled-mining extension to getblocktemplate (mutations, proposals, and soft-fork rules tokens such as reduced_data); defines wire capabilities without guaranteeing individual hasher template autonomy.
