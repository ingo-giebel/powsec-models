---
title: "Decentralization in Bitcoin and Ethereum Networks"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "gencer-2018-decentralization-bitcoin"
---
# Decentralization in Bitcoin and Ethereum Networks

This record registers and evaluates *Decentralization in Bitcoin and Ethereum Networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gencer, A. E., Basu, S., Eyal, I., van Renesse, R., & Sirer, E. G. (2018). *Decentralization in Bitcoin and Ethereum Networks*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-662-58387-6_24).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gencer-2018-decentralization-bitcoin",
  "type": "paper-conference",
  "title": "Decentralization in Bitcoin and Ethereum Networks",
  "author": [
    {
      "given": "Adem Efe",
      "family": "Gencer"
    },
    {
      "given": "Soumya",
      "family": "Basu"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Robbert",
      "family": "van Renesse"
    },
    {
      "given": "Emin G\u00fcn",
      "family": "Sirer"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1007/978-3-662-58387-6_24",
  "DOI": "10.1007/978-3-662-58387-6_24"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-662-58387-6_24`, arXiv `1801.03998`, OpenAlex `W2783808332`). Inspected registry bibliographic record, venue classification, and citation metadata (`551` recorded citations at verification). A verified local artifact (`application/pdf`, `1190996` bytes, SHA-256 `bc66c9f9750813f61dc6950b2cb62713c8f200d63dc92cb440b0549c6e9d0132`) and full registry metadata snapshot (SHA-256 `2a129f11369c452120e0da04b842a9d22ac99303086d5271c8c777363f6a8c54`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Gencer et al. FC'18 empirical measurement of mining power and network centralization. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
