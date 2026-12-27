---
title: "Time-Dilation Attacks on the Lightning Network"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "riard-2021-time-dilation-attacks"
---
# Time-Dilation Attacks on the Lightning Network

This record registers and evaluates *Time-Dilation Attacks on the Lightning Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Riard, A., & Naumenko, G. (2021). *Time-Dilation Attacks on the Lightning Network*. Cryptoeconomic Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.21428/58320208.6ac6960a).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "riard-2021-time-dilation-attacks",
  "type": "article-journal",
  "title": "Time-Dilation Attacks on the Lightning Network",
  "author": [
    {
      "given": "Antoine",
      "family": "Riard"
    },
    {
      "given": "Gleb",
      "family": "Naumenko"
    }
  ],
  "container-title": "Cryptoeconomic Systems",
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
  "URL": "https://doi.org/10.21428/58320208.6ac6960a",
  "DOI": "10.21428/58320208.6ac6960a"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.21428/58320208.6ac6960a`, arXiv `2006.01418`, OpenAlex `W3033494077`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `22` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `742095` bytes, SHA-256 `067d1cf165cb0c0a3bd30396338629accdae50fa6d04a981b66d8fa0f416fcf8`) and full registry metadata snapshot (SHA-256 `4c4f111bb6f12af554e99dbe513e51edeb2179b4449848bd706f83cf915f1d46`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
