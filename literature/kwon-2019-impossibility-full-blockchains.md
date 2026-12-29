---
title: "Impossibility of Full Decentralization in Permissionless Blockchains"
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
reference_key: "kwon-2019-impossibility-full-blockchains"
---
# Impossibility of Full Decentralization in Permissionless Blockchains

This record registers and evaluates *Impossibility of Full Decentralization in Permissionless Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kwon, Y., Liu, J., Kim, M., Song, D. X., & Kim, Y. (2019). *Impossibility of Full Decentralization in Permissionless Blockchains*. ACM Conference on Advances in Financial Technologies (AFT). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3318041.3355463).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kwon-2019-impossibility-full-blockchains",
  "type": "paper-conference",
  "title": "Impossibility of Full Decentralization in Permissionless Blockchains",
  "author": [
    {
      "given": "Yu\u2010Jin",
      "family": "Kwon"
    },
    {
      "given": "Jian",
      "family": "Liu"
    },
    {
      "given": "Minjeong",
      "family": "Kim"
    },
    {
      "given": "Dawn Xiaodong",
      "family": "Song"
    },
    {
      "given": "Yongdae",
      "family": "Kim"
    }
  ],
  "container-title": "ACM Conference on Advances in Financial Technologies (AFT)",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1145/3318041.3355463",
  "DOI": "10.1145/3318041.3355463"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3318041.3355463`, arXiv `1905.05158`, OpenAlex `W2982117380`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `108` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2708705` bytes, SHA-256 `d2664e93bad78357080a4d9fc594f53ff7427b05a8c220f2c4909d3665508cbd`) and full registry metadata snapshot (SHA-256 `8a99b1a1ab62bcb2d9d9ceae2f7bea4b58a4a75fcaae1a34b7bef61406d11138`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
