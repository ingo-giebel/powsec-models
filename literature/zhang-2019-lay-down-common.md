---
title: "Lay Down the Common Metrics: Evaluating Proof-of-Work Consensus Protocols' Security"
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
reference_key: "zhang-2019-lay-down-common"
---
# Lay Down the Common Metrics: Evaluating Proof-of-Work Consensus Protocols' Security

This record registers and evaluates *Lay Down the Common Metrics: Evaluating Proof-of-Work Consensus Protocols' Security* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhang, R., & Preneel, B. (2019). *Lay Down the Common Metrics: Evaluating Proof-of-Work Consensus Protocols' Security*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2019.00086).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "zhang-2019-lay-down-common",
  "type": "paper-conference",
  "title": "Lay Down the Common Metrics: Evaluating Proof-of-Work Consensus Protocols' Security",
  "author": [
    {
      "given": "Ren",
      "family": "Zhang"
    },
    {
      "given": "Bart",
      "family": "Preneel"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1109/sp.2019.00086",
  "DOI": "10.1109/sp.2019.00086"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2019.00086`, OpenAlex `W2974835633`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `135` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1637240` bytes, SHA-256 `7cf5d8a4856afbce4ea9c83b2e167fe89d168a1f426ad5ccd0330114fd22e9a7`) and full registry metadata snapshot (SHA-256 `091926ac3d074b8c0dd707d46f43c714ceb44d350dbf5a0fbe58bfb85b6f1fa2`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Zhang & Preneel S&P'19 multi-attack quantitative evaluation of PoW consensus protocols. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
