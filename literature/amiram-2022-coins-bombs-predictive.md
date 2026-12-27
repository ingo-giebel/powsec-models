---
title: "Coins for Bombs: The Predictive Ability of On‐Chain Transfers for Terrorist Attacks"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "amiram-2022-coins-bombs-predictive"
---
# Coins for Bombs: The Predictive Ability of On‐Chain Transfers for Terrorist Attacks

This record registers and evaluates *Coins for Bombs: The Predictive Ability of On‐Chain Transfers for Terrorist Attacks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Amiram, D., Jorgensen, B. N., & Rabetti, D. (2022). *Coins for Bombs: The Predictive Ability of On‐Chain Transfers for Terrorist Attacks*. Journal of Accounting Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/1475-679x.12430).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "amiram-2022-coins-bombs-predictive",
  "type": "article-journal",
  "title": "Coins for Bombs: The Predictive Ability of On\u2010Chain Transfers for Terrorist Attacks",
  "author": [
    {
      "given": "Dan",
      "family": "Amiram"
    },
    {
      "given": "Bj\u00f8rn N.",
      "family": "Jorgensen"
    },
    {
      "given": "Daniel",
      "family": "Rabetti"
    }
  ],
  "container-title": "Journal of Accounting Research",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1111/1475-679x.12430",
  "DOI": "10.1111/1475-679x.12430"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/1475-679x.12430`, OpenAlex `W4220974364`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `95` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6d03e50e55df074af3bebac44fc25dc3f659d13c7b1fb4962afc8dbdef3dc580`) are staged outside version control under gitignored `literature/downloads/metadata/amiram-2022-coins-bombs-predictive.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
