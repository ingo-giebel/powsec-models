---
title: "Efficient MDP Analysis for Selfish-Mining in Blockchains"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "zur-2020-efficient-mdp-analysis"
---
# Efficient MDP Analysis for Selfish-Mining in Blockchains

This record registers and evaluates *Efficient MDP Analysis for Selfish-Mining in Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zur, R. B., Eyal, I., & Tamar, A. (2020). *Efficient MDP Analysis for Selfish-Mining in Blockchains*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3419614.3423264).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zur-2020-efficient-mdp-analysis",
  "type": "paper-conference",
  "title": "Efficient MDP Analysis for Selfish-Mining in Blockchains",
  "author": [
    {
      "given": "Roi Bar",
      "family": "Zur"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Aviv",
      "family": "Tamar"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1145/3419614.3423264",
  "DOI": "10.1145/3419614.3423264"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3419614.3423264`, arXiv `2007.05614`, OpenAlex `W3097446043`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `64` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1020983` bytes, SHA-256 `836344c5f5b387f2c98b1ae08ee3fddf3d427bc8c2dd3f9fdadf489b2bb291c3`) and full registry metadata snapshot (SHA-256 `90ee631f28e6ef78650bb404c0f484c33473ba5b9ab621b0a4535999ca68a956`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Bar-Zur-Eyal-Tamar AFT'20 deep-RL optimal selfish mining with discount factors. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
