---
title: "Analyzing decision-making in blockchain governance"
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
reference_key: "sch-2023-analyzing-decision-making"
---
# Analyzing decision-making in blockchain governance

This record registers and evaluates *Analyzing decision-making in blockchain governance* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Schädler, L., Lustenberger, M., & Spychiger, F. (2023). *Analyzing decision-making in blockchain governance*. Frontiers in Blockchain. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fbloc.2023.1256651).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sch-2023-analyzing-decision-making",
  "type": "article-journal",
  "title": "Analyzing decision-making in blockchain governance",
  "author": [
    {
      "given": "Lukas",
      "family": "Sch\u00e4dler"
    },
    {
      "given": "Michael",
      "family": "Lustenberger"
    },
    {
      "given": "Florian",
      "family": "Spychiger"
    }
  ],
  "container-title": "Frontiers in Blockchain",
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
  "URL": "https://doi.org/10.3389/fbloc.2023.1256651",
  "DOI": "10.3389/fbloc.2023.1256651"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fbloc.2023.1256651`, OpenAlex `W4386032878`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `30` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0bd5c8b40d8b0ce4d0a9b4137c856d1aa40a0a049b266d21280f23aa3fb544bb`) are staged outside version control under gitignored `literature/downloads/metadata/sch-2023-analyzing-decision-making.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
