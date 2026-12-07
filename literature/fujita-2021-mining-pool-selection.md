---
title: "Mining Pool Selection under Block WithHolding Attack"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "fujita-2021-mining-pool-selection"
---
# Mining Pool Selection under Block WithHolding Attack

This record registers and evaluates *Mining Pool Selection under Block WithHolding Attack* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fujita, K., Zhang, Y., Sasabe, M., & Kasahara, S. (2021). *Mining Pool Selection under Block WithHolding Attack*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app11041617).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fujita-2021-mining-pool-selection",
  "type": "article-journal",
  "title": "Mining Pool Selection under Block WithHolding Attack",
  "author": [
    {
      "given": "Kentaro",
      "family": "Fujita"
    },
    {
      "given": "Yuanyu",
      "family": "Zhang"
    },
    {
      "given": "Masahiro",
      "family": "Sasabe"
    },
    {
      "given": "Shoji",
      "family": "Kasahara"
    }
  ],
  "container-title": "Applied Sciences",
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
  "URL": "https://doi.org/10.3390/app11041617",
  "DOI": "10.3390/app11041617"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app11041617`, OpenAlex `W3130901232`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `20` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7206e63b877f9d5e92d2efe50607efb022ffc01ba5fb9975c048037bd040cc9f`) are staged outside version control under gitignored `literature/downloads/metadata/fujita-2021-mining-pool-selection.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 job-negotiation template dispersion, and contentious soft-fork signaling. Methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
