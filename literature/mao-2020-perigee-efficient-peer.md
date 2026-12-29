---
title: "Perigee: Efficient Peer-to-Peer Network Design for Blockchains"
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
reference_key: "mao-2020-perigee-efficient-peer"
---
# Perigee: Efficient Peer-to-Peer Network Design for Blockchains

This record registers and evaluates *Perigee: Efficient Peer-to-Peer Network Design for Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mao, Y., Deb, S., Venkatakrishnan, S. B., Kannan, S., & Srinivasan, K. (2020). *Perigee: Efficient Peer-to-Peer Network Design for Blockchains*. ACM Symposium on Principles of Distributed Computing (PODC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3382734.3405704).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mao-2020-perigee-efficient-peer",
  "type": "paper-conference",
  "title": "Perigee: Efficient Peer-to-Peer Network Design for Blockchains",
  "author": [
    {
      "given": "Yifan",
      "family": "Mao"
    },
    {
      "given": "Soubhik",
      "family": "Deb"
    },
    {
      "given": "Shaileshh Bojja",
      "family": "Venkatakrishnan"
    },
    {
      "given": "Sreeram",
      "family": "Kannan"
    },
    {
      "given": "Kannan",
      "family": "Srinivasan"
    }
  ],
  "container-title": "ACM Symposium on Principles of Distributed Computing (PODC)",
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
  "URL": "https://doi.org/10.1145/3382734.3405704",
  "DOI": "10.1145/3382734.3405704"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3382734.3405704`, arXiv `2006.14186`, OpenAlex `W3046804363`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `102` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2123376` bytes, SHA-256 `9bfb7dbfb478ae69fdb43ecf7761d1c00577b7629f477548fbd8e9fddc2818f1`) and full registry metadata snapshot (SHA-256 `4edc98682dfcac5d5839746b70d2a2130634fb17547a5b447a41603e12d3979d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
