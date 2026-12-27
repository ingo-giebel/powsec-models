---
title: "Bitcoin Mining Pools: A Cooperative Game Theoretic Analysis"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "lewenberg-2015-bitcoin-mining-pools-cooperative"
---
# Bitcoin Mining Pools: A Cooperative Game Theoretic Analysis

This record registers and evaluates *Bitcoin Mining Pools: A Cooperative Game Theoretic Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lewenberg, Y., Bachrach, Y., Sompolinsky, Y., Zohar, A., & Rosenschein, J. S. (2015). *Bitcoin Mining Pools: A Cooperative Game Theoretic Analysis*. Proceedings of the 2015 International Conference on Autonomous Agents and Multiagent Systems (AAMAS 2015). Retrieved December 7, 2026, from [primary source](https://www.ifaamas.org/Proceedings/aamas2015/aamas/p919.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lewenberg-2015-bitcoin-mining-pools-cooperative",
  "type": "paper-conference",
  "title": "Bitcoin Mining Pools: A Cooperative Game Theoretic Analysis",
  "author": [
    {
      "given": "Yoad",
      "family": "Lewenberg"
    },
    {
      "given": "Yoram",
      "family": "Bachrach"
    },
    {
      "given": "Yonatan",
      "family": "Sompolinsky"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
    },
    {
      "given": "Jeffrey S.",
      "family": "Rosenschein"
    }
  ],
  "container-title": "Proceedings of the 2015 International Conference on Autonomous Agents and Multiagent Systems (AAMAS 2015)",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://www.ifaamas.org/Proceedings/aamas2015/aamas/p919.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2263222003`, canonical URL `https://www.ifaamas.org/Proceedings/aamas2015/aamas/p919.pdf`; indexed venue `IFAAMAS Proceedings`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by OpenAlex; `177` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `719801` bytes, SHA-256 `9ceea4875b31b4647a55aa6dfb47be9788477d6d3428a7ded1091bc835d24b8e`) and full registry metadata snapshot (SHA-256 `e0ce929423e08395ca6fef33ae816ca112e466027fac14c4b78542f209267699`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Cooperative transferable-utility game model proving empty-core instability and miner pool-switching oscillations under network propagation delays and non-linear variance-reduction payoffs. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
