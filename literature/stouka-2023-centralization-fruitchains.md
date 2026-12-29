---
title: "On the (De) centralization of FruitChains"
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
reference_key: "stouka-2023-centralization-fruitchains"
---
# On the (De) centralization of FruitChains

This record registers and evaluates *On the (De) centralization of FruitChains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Stouka, A., & Zacharias, T. (2023). *On the (De) centralization of FruitChains*. IEEE Computer Security Foundations Workshop (CSFW). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/csf57540.2023.00020).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "stouka-2023-centralization-fruitchains",
  "type": "paper-conference",
  "title": "On the (De) centralization of FruitChains",
  "author": [
    {
      "given": "Aikaterini-Panagiota",
      "family": "Stouka"
    },
    {
      "given": "Thomas",
      "family": "Zacharias"
    }
  ],
  "container-title": "IEEE Computer Security Foundations Workshop (CSFW)",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1109/csf57540.2023.00020",
  "DOI": "10.1109/csf57540.2023.00020"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/csf57540.2023.00020`, arXiv `2307.12422`, OpenAlex `W4385261597`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `450488` bytes, SHA-256 `c568a4f22420ab9a784f7b36922043e46bb59cac0c9dd6a87c4433d426e72f0e`) and full registry metadata snapshot (SHA-256 `835be9ad171efe6a93f6f674211d3c50ff56f67de7c57bf72fb750008865adf1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
