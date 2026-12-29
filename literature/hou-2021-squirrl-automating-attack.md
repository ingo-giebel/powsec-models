---
title: "SquirRL: Automating Attack Analysis on Blockchain Incentive Mechanisms with Deep Reinforcement Learning"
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
reference_key: "hou-2021-squirrl-automating-attack"
---
# SquirRL: Automating Attack Analysis on Blockchain Incentive Mechanisms with Deep Reinforcement Learning

This record registers and evaluates *SquirRL: Automating Attack Analysis on Blockchain Incentive Mechanisms with Deep Reinforcement Learning* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hou, C., Zhou, M., Ji, Y., Daian, P., Tramèr, F., Fanti, G. C., & Juels, A. (2021). *SquirRL: Automating Attack Analysis on Blockchain Incentive Mechanisms with Deep Reinforcement Learning*. Network and Distributed System Security Symposium. Retrieved December 7, 2026, from [primary source](https://doi.org/10.14722/ndss.2021.24188).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hou-2021-squirrl-automating-attack",
  "type": "paper-conference",
  "title": "SquirRL: Automating Attack Analysis on Blockchain Incentive Mechanisms with Deep Reinforcement Learning",
  "author": [
    {
      "given": "Charlie",
      "family": "Hou"
    },
    {
      "given": "Mingxun",
      "family": "Zhou"
    },
    {
      "given": "Yan",
      "family": "Ji"
    },
    {
      "given": "Phil",
      "family": "Daian"
    },
    {
      "given": "Florian",
      "family": "Tram\u00e8r"
    },
    {
      "given": "Giulia C.",
      "family": "Fanti"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "Network and Distributed System Security Symposium",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.14722/ndss.2021.24188",
  "DOI": "10.14722/ndss.2021.24188"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.14722/ndss.2021.24188`, arXiv `1912.01798`, OpenAlex `W3139010521`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `92` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4a73feca5ed5b1d21f084b0dad6ec40f26894845a944ceee2a2055e2d315379b`) are staged outside version control under gitignored `literature/downloads/metadata/hou-2021-squirrl-automating-attack.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
