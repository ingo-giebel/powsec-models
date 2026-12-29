---
title: "A Comprehensive Study of the Bitcoin P2P Network"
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
reference_key: "eisenbarth-2021-comprehensive-study-p2p"
---
# A Comprehensive Study of the Bitcoin P2P Network

This record registers and evaluates *A Comprehensive Study of the Bitcoin P2P Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Eisenbarth, J., Cholez, T., & Perrin, O. (2021). *A Comprehensive Study of the Bitcoin P2P Network*. Conference on Blockchain Research & Applications for Innovative Networks and Services (BRAINS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/brains52497.2021.9569782).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "eisenbarth-2021-comprehensive-study-p2p",
  "type": "paper-conference",
  "title": "A Comprehensive Study of the Bitcoin P2P Network",
  "author": [
    {
      "given": "Jean-Philippe",
      "family": "Eisenbarth"
    },
    {
      "given": "Thibault",
      "family": "Cholez"
    },
    {
      "given": "Olivier",
      "family": "Perrin"
    }
  ],
  "container-title": "Conference on Blockchain Research & Applications for Innovative Networks and Services (BRAINS)",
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
  "URL": "https://doi.org/10.1109/brains52497.2021.9569782",
  "DOI": "10.1109/brains52497.2021.9569782"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/brains52497.2021.9569782`, OpenAlex `W3207992313`). Inspected abstract and bibliographic scope (826 characters of registry abstract text; `27` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `457725` bytes, SHA-256 `cf5e64ee4f1597d88136c78462cb5cc6be19775bd447743ff26c778bf34b1a40`) and full registry metadata snapshot (SHA-256 `ea7d558075cb9268d1136c378a1d98b77a80e8b68d9e351efb2137f9901c7a8b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
