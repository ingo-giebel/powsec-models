---
title: "Bitcoin: A Natural Oligopoly"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "arnosti-2022-bitcoin-natural-oligopoly"
---
# Bitcoin: A Natural Oligopoly

This record registers and evaluates *Bitcoin: A Natural Oligopoly* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Arnosti, N., & Weinberg, S. M. (2022). *Bitcoin: A Natural Oligopoly*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2021.4095).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "arnosti-2022-bitcoin-natural-oligopoly",
  "type": "article-journal",
  "title": "Bitcoin: A Natural Oligopoly",
  "author": [
    {
      "given": "Nick",
      "family": "Arnosti"
    },
    {
      "given": "Seth Matthew",
      "family": "Weinberg"
    }
  ],
  "container-title": "Management Science",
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
  "URL": "https://doi.org/10.1287/mnsc.2021.4095",
  "DOI": "10.1287/mnsc.2021.4095"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2021.4095`, arXiv `1811.08572`, OpenAlex `W2901107568`). Inspected conference extended abstract and bibliographic scope (687 characters of registry abstract text; `149` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `270355` bytes, SHA-256 `5fcfa75cad54f812ce4c25b00f43acbea883382aa64ba0ff94768c722fe7c6ca`, 1-page ITCS 2019 LIPIcs extended abstract, Art. No. 5, pp. 5:1–5:1) and full registry metadata snapshot (SHA-256 `2681d58409e8fc42cce45653eea68283044a2beadf6709d7c0a1e851348ad999`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Arnosti & Weinberg (2022) cost-asymmetry natural oligopoly theorem in Proof-of-Work mining. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
