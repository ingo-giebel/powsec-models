---
title: "Erlay: Efficient Transaction Relay for Bitcoin"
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
reference_key: "naumenko-2019-erlay-efficient-transaction"
---
# Erlay: Efficient Transaction Relay for Bitcoin

This record registers and evaluates *Erlay: Efficient Transaction Relay for Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Naumenko, G., Maxwell, G., Wuille, P., Fedorova, A., & Beschastnikh, I. (2019). *Erlay: Efficient Transaction Relay for Bitcoin*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3319535.3354237).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "naumenko-2019-erlay-efficient-transaction",
  "type": "paper-conference",
  "title": "Erlay: Efficient Transaction Relay for Bitcoin",
  "author": [
    {
      "given": "Gleb",
      "family": "Naumenko"
    },
    {
      "given": "Gregory",
      "family": "Maxwell"
    },
    {
      "given": "Pieter",
      "family": "Wuille"
    },
    {
      "given": "Alexandra",
      "family": "Fedorova"
    },
    {
      "given": "Ivan",
      "family": "Beschastnikh"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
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
  "URL": "https://doi.org/10.1145/3319535.3354237",
  "DOI": "10.1145/3319535.3354237"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3319535.3354237`, arXiv `1905.10518`, OpenAlex `W2946936847`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `118` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1245623` bytes, SHA-256 `bec71d7be4a2739ad7f4975c944fbf9ca4fa9a639d81a6a60d3f15790e9be7b8`) and full registry metadata snapshot (SHA-256 `c0624e81b8028d8530be505b6ab8542469b3fb94bfe9b526ea3fbea717d6192a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
