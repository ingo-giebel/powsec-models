---
title: "Rational Censorship Attack: Breaking Blockchain with a Blackboard"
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
reference_key: "yeo-2026-rational-censorship-attack"
---
# Rational Censorship Attack: Breaking Blockchain with a Blackboard

This record registers and evaluates *Rational Censorship Attack: Breaking Blockchain with a Blackboard* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yeo, M., & Zhang, H. (2026). *Rational Censorship Attack: Breaking Blockchain with a Blackboard*. Lecture notes in operations research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-032-13377-9_2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yeo-2026-rational-censorship-attack",
  "type": "paper-conference",
  "title": "Rational Censorship Attack: Breaking Blockchain with a Blackboard",
  "author": [
    {
      "given": "Michelle",
      "family": "Yeo"
    },
    {
      "given": "Haoqian",
      "family": "Zhang"
    }
  ],
  "container-title": "Lecture notes in operations research",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1007/978-3-032-13377-9_2",
  "DOI": "10.1007/978-3-032-13377-9_2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-032-13377-9_2`, arXiv `2507.01453`, OpenAlex `W7128904099`). Inspected registry bibliographic record, venue classification, and citation metadata (`2` recorded citations at verification). A verified local artifact (`application/pdf`, `659024` bytes, SHA-256 `6eb6c2ba121cce5c3cf9e3749781e31f44b77737f85b195897e9b39d9ba8534f`) and full registry metadata snapshot (SHA-256 `c6d79a1784c64c4ca1d7ac29aad6826197bd3161c80d9ea9a84662cbf84d9077`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `12/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
