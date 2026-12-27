---
title: "Hurst’s rescaled range statistical analysis for pseudorandom number generators used in physical simulations"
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
reference_key: "gammel-1998-hurst-rescaled-range"
---
# Hurst’s rescaled range statistical analysis for pseudorandom number generators used in physical simulations

This record registers and evaluates *Hurst’s rescaled range statistical analysis for pseudorandom number generators used in physical simulations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gammel, B. M. (1998). *Hurst’s rescaled range statistical analysis for pseudorandom number generators used in physical simulations*. Physical review. E, Statistical physics, plasmas, fluids, and related interdisciplinary topics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1103/physreve.58.2586).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gammel-1998-hurst-rescaled-range",
  "type": "article-journal",
  "title": "Hurst\u2019s rescaled range statistical analysis for pseudorandom number generators used in physical simulations",
  "author": [
    {
      "given": "B. M.",
      "family": "Gammel"
    }
  ],
  "container-title": "Physical review. E, Statistical physics, plasmas, fluids, and related interdisciplinary topics",
  "issued": {
    "date-parts": [
      [
        1998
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
  "URL": "https://doi.org/10.1103/physreve.58.2586",
  "DOI": "10.1103/physreve.58.2586"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1103/physreve.58.2586`, OpenAlex `W2092191585`). Inspected abstract and bibliographic scope (484 characters of registry abstract text; `33` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `272519` bytes, SHA-256 `be4d154b226e675574b6477764f54e316b1f255f80e589ec4c720f68eafe44ce`) and full registry metadata snapshot (SHA-256 `f596f64a5533696f11f978e832248c5da4061567698f01947407a5d1300247e4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
