---
title: "Smart Contract: Attacks and Protections"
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
reference_key: "sayeed-2020-smart-contract-attacks"
---
# Smart Contract: Attacks and Protections

This record registers and evaluates *Smart Contract: Attacks and Protections* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sayeed, S., Marco-Gisbert, H., & Caira, T. (2020). *Smart Contract: Attacks and Protections*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2020.2970495).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sayeed-2020-smart-contract-attacks",
  "type": "article-journal",
  "title": "Smart Contract: Attacks and Protections",
  "author": [
    {
      "given": "Sarwar",
      "family": "Sayeed"
    },
    {
      "given": "H\u00e9ctor",
      "family": "Marco-Gisbert"
    },
    {
      "given": "Tom",
      "family": "Caira"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2020.2970495",
  "DOI": "10.1109/access.2020.2970495"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2020.2970495`, OpenAlex `W3004205122`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `446` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1299973` bytes, SHA-256 `b7a48b00c5e83f219994efa2fbed2acadee73203bfea084771b54e302a7777ac`) and full registry metadata snapshot (SHA-256 `f0dff9ed5f67b5bf2557bbb28ff23fc44c48e6ce4115a89aa67a55e3cb21e674`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
