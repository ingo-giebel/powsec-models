---
title: "Exploring the Attack Surface of Blockchain: A Comprehensive Survey"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "saad-2020-exploring-attack-surface"
---
# Exploring the Attack Surface of Blockchain: A Comprehensive Survey

This record registers and evaluates *Exploring the Attack Surface of Blockchain: A Comprehensive Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Saad, M., Spaulding, J., Njilla, L., Kamhoua, C., Shetty, S. S., Nyang, D., & Mohaisen, D. (2020). *Exploring the Attack Surface of Blockchain: A Comprehensive Survey*. IEEE Communications Surveys & Tutorials. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/comst.2020.2975999).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "saad-2020-exploring-attack-surface",
  "type": "article-journal",
  "title": "Exploring the Attack Surface of Blockchain: A Comprehensive Survey",
  "author": [
    {
      "given": "Muhammad",
      "family": "Saad"
    },
    {
      "given": "Jeffrey",
      "family": "Spaulding"
    },
    {
      "given": "Laurent",
      "family": "Njilla"
    },
    {
      "given": "Charles",
      "family": "Kamhoua"
    },
    {
      "given": "Sachin S.",
      "family": "Shetty"
    },
    {
      "given": "DaeHun",
      "family": "Nyang"
    },
    {
      "given": "David",
      "family": "Mohaisen"
    }
  ],
  "container-title": "IEEE Communications Surveys & Tutorials",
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
  "URL": "https://doi.org/10.1109/comst.2020.2975999",
  "DOI": "10.1109/comst.2020.2975999"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/comst.2020.2975999`, arXiv `1904.03487`, OpenAlex `W3009153228`). Inspected abstract and bibliographic scope (1083 characters of registry abstract text; `550` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2806614` bytes, SHA-256 `b7c080cb8ea0f511b93c2eeb78f5088fb2e2571a6c4b8c307350e79d25b7800f`) and full registry metadata snapshot (SHA-256 `13cec67e512713856c3e6eb42c0f769c9def284ac919d91b8383778c13700ebd`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
