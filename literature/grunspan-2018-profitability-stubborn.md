---
title: "On profitability of stubborn mining"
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
reference_key: "grunspan-2018-profitability-stubborn"
---
# On profitability of stubborn mining

This record registers and evaluates *On profitability of stubborn mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grunspan, C., & Pérez-Marco, R. (2018). *On profitability of stubborn mining*. arXiv Preprint (1808.01041). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1808.01041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grunspan-2018-profitability-stubborn",
  "type": "report",
  "title": "On profitability of stubborn mining",
  "author": [
    {
      "given": "Cyril",
      "family": "Grunspan"
    },
    {
      "given": "Ricardo",
      "family": "P\u00e9rez-Marco"
    }
  ],
  "container-title": "arXiv Preprint (1808.01041)",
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
  "URL": "https://arxiv.org/abs/1808.01041",
  "DOI": "10.48550/arxiv.1808.01041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1808.01041`, arXiv `1808.01041`). Inspected abstract and bibliographic scope (613 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7c9280af428ffb7ae0c393a35da8270b693830c28960fc4074801bd4f4e25bf2`) are staged outside version control under gitignored `literature/downloads/metadata/grunspan-2018-profitability-stubborn.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 job-negotiation template dispersion, and contentious soft-fork signaling. Specific anchor note: Grunspan & Perez-Marco (2018) exact martingale profitability analysis of stubborn mining. Methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
