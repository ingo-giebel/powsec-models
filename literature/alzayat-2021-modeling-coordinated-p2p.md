---
title: "Modeling Coordinated vs. P2P Mining: An Analysis of Inefficiency and Inequality in Proof-of-Work Blockchains"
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
reference_key: "alzayat-2021-modeling-coordinated-p2p"
---
# Modeling Coordinated vs. P2P Mining: An Analysis of Inefficiency and Inequality in Proof-of-Work Blockchains

This record registers and evaluates *Modeling Coordinated vs. P2P Mining: An Analysis of Inefficiency and Inequality in Proof-of-Work Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alzayat, M., Messias, J., Chandrasekaran, B., Gummadi, K. P., & Loiseau, P. (2021). *Modeling Coordinated vs. P2P Mining: An Analysis of Inefficiency and Inequality in Proof-of-Work Blockchains*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2106.02970).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alzayat-2021-modeling-coordinated-p2p",
  "type": "report",
  "title": "Modeling Coordinated vs. P2P Mining: An Analysis of Inefficiency and Inequality in Proof-of-Work Blockchains",
  "author": [
    {
      "given": "Mohamed",
      "family": "Alzayat"
    },
    {
      "given": "Johnnatan",
      "family": "Messias"
    },
    {
      "given": "B.",
      "family": "Chandrasekaran"
    },
    {
      "given": "Krishna P.",
      "family": "Gummadi"
    },
    {
      "given": "Patrick",
      "family": "Loiseau"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2106.02970",
  "DOI": "10.48550/arxiv.2106.02970"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2106.02970`, arXiv `2106.02970`, OpenAlex `W3167358743`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2708502` bytes, SHA-256 `09eddc647c647d07b7d71d6478c82f0a561e59cda6bfde334c4d89c61060b2bf`) and full registry metadata snapshot (SHA-256 `e79e850e89887ce3a607197f417c39c6d9c711a32206457bef2dee4479b2be68`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
