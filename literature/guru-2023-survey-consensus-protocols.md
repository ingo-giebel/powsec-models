---
title: "A Survey on Consensus Protocols and Attacks on Blockchain Technology"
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
reference_key: "guru-2023-survey-consensus-protocols"
---
# A Survey on Consensus Protocols and Attacks on Blockchain Technology

This record registers and evaluates *A Survey on Consensus Protocols and Attacks on Blockchain Technology* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Guru, A., Mohanta, B. K., Mohapatra, H., Al-Turjman, F. M., Altrjman, C., & Yadav, A. (2023). *A Survey on Consensus Protocols and Attacks on Blockchain Technology*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app13042604).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "guru-2023-survey-consensus-protocols",
  "type": "article-journal",
  "title": "A Survey on Consensus Protocols and Attacks on Blockchain Technology",
  "author": [
    {
      "given": "Abhishek",
      "family": "Guru"
    },
    {
      "given": "Bhabendu Kumar",
      "family": "Mohanta"
    },
    {
      "given": "Hitesh",
      "family": "Mohapatra"
    },
    {
      "given": "Fadi M.",
      "family": "Al-Turjman"
    },
    {
      "given": "Chadi",
      "family": "Altrjman"
    },
    {
      "given": "Arvind",
      "family": "Yadav"
    }
  ],
  "container-title": "Applied Sciences",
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
  "URL": "https://doi.org/10.3390/app13042604",
  "DOI": "10.3390/app13042604"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app13042604`, OpenAlex `W4321374905`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `131` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cbef7753364eb26127265d16f25d3a31fe146140f2bd63e5a05a3464594a842b`) are staged outside version control under gitignored `literature/downloads/metadata/guru-2023-survey-consensus-protocols.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
