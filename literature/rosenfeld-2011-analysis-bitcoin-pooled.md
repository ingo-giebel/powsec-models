---
title: "Analysis of Bitcoin Pooled Mining Reward Systems"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "rosenfeld-2011-analysis-bitcoin-pooled"
---
# Analysis of Bitcoin Pooled Mining Reward Systems

This record registers and evaluates *Analysis of Bitcoin Pooled Mining Reward Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rosenfeld, M. (2011). *Analysis of Bitcoin Pooled Mining Reward Systems*. arXiv Preprint (1112.4980). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1112.4980).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rosenfeld-2011-analysis-bitcoin-pooled",
  "type": "report",
  "title": "Analysis of Bitcoin Pooled Mining Reward Systems",
  "author": [
    {
      "given": "Meni",
      "family": "Rosenfeld"
    }
  ],
  "container-title": "arXiv Preprint (1112.4980)",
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
  "URL": "https://arxiv.org/abs/1112.4980",
  "DOI": "10.48550/arxiv.1112.4980"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1112.4980`, arXiv `1112.4980`). Inspected abstract and bibliographic scope (229 characters of registry abstract text; `50` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `363163` bytes, SHA-256 `1c6632cb68d3aec51bca4b3254d3d2c1f2e3354bba3b1cae8cb0debf42b0ed16`) and full registry metadata snapshot (SHA-256 `b937d8b1db492e923e4025fba7c3963248b90e6f5e873b70c26ab27977420abf`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 job-negotiation template dispersion, and contentious soft-fork signaling. Specific anchor note: Rosenfeld (2011) foundational analysis of PPLNS, PPS, and pool-hopping reward schemes. Methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
