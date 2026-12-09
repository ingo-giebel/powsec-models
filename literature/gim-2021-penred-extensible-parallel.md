---
title: "PenRed: An extensible and parallel Monte-Carlo framework for radiation transport based on PENELOPE"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "gim-2021-penred-extensible-parallel"
---
# PenRed: An extensible and parallel Monte-Carlo framework for radiation transport based on PENELOPE

This record registers and evaluates *PenRed: An extensible and parallel Monte-Carlo framework for radiation transport based on PENELOPE* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Giménez-Alventosa, V., Gómez, V. G., & Oliver, S. (2021). *PenRed: An extensible and parallel Monte-Carlo framework for radiation transport based on PENELOPE*. Computer Physics Communications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cpc.2021.108065).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gim-2021-penred-extensible-parallel",
  "type": "article-journal",
  "title": "PenRed: An extensible and parallel Monte-Carlo framework for radiation transport based on PENELOPE",
  "author": [
    {
      "given": "Vicent",
      "family": "Gim\u00e9nez-Alventosa"
    },
    {
      "given": "Vicent Gim\u00e9nez",
      "family": "G\u00f3mez"
    },
    {
      "given": "S.",
      "family": "Oliver"
    }
  ],
  "container-title": "Computer Physics Communications",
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
  "URL": "https://doi.org/10.1016/j.cpc.2021.108065",
  "DOI": "10.1016/j.cpc.2021.108065"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cpc.2021.108065`, arXiv `2003.00796`, OpenAlex `W3007979856`). Inspected registry bibliographic record, venue classification, and citation metadata (`24` recorded citations at verification). A verified local artifact (`application/pdf`, `834786` bytes, SHA-256 `f28bd71a96f3231c5b62c2617dd64a1cf31e16ba0107ca3130152b6137af25b8`) and full registry metadata snapshot (SHA-256 `a50cd152c00a3b0a4de99448a3ade731a0edd3b155c9d2ab204995c0d22a5bf0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
