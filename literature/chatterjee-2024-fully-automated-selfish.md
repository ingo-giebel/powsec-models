---
title: "Fully Automated Selfish Mining Analysis in Efficient Proof Systems Blockchains"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "chatterjee-2024-fully-automated-selfish"
---
# Fully Automated Selfish Mining Analysis in Efficient Proof Systems Blockchains

This record registers and evaluates *Fully Automated Selfish Mining Analysis in Efficient Proof Systems Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chatterjee, K., Ebrahimzadeh, A., Karrabi, M., Pietrzak, K., Yeo, M., & Žikelić, Đ. (2024). *Fully Automated Selfish Mining Analysis in Efficient Proof Systems Blockchains*. ACM Symposium on Principles of Distributed Computing (PODC). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2405.04420), DOI [10.1145/3662158.3662769](https://doi.org/10.1145/3662158.3662769).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chatterjee-2024-fully-automated-selfish",
  "type": "paper-conference",
  "title": "Fully Automated Selfish Mining Analysis in Efficient Proof Systems Blockchains",
  "author": [
    {
      "given": "Krishnendu",
      "family": "Chatterjee"
    },
    {
      "given": "Amirali",
      "family": "Ebrahimzadeh"
    },
    {
      "given": "Mehrdad",
      "family": "Karrabi"
    },
    {
      "given": "Krzysztof",
      "family": "Pietrzak"
    },
    {
      "given": "Michelle",
      "family": "Yeo"
    },
    {
      "given": "\u0110or\u0111e",
      "family": "\u017dikeli\u0107"
    }
  ],
  "container-title": "ACM Symposium on Principles of Distributed Computing (PODC)",
  "publisher": "Association for Computing Machinery",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://arxiv.org/abs/2405.04420",
  "DOI": "10.1145/3662158.3662769"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.1145/3662158.3662769`, arXiv `2405.04420`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `942436` bytes, SHA-256 `ebb29526d7a99785e54fb4da1f05c0fbc5259413a2e71bd6abd051e2279383ed`) and full registry metadata snapshot (SHA-256 `76f1c5607cf515ee8d78cb6ae2b13a0b06a715e1179b3d7a1ea2ce3823087d4c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `64/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
