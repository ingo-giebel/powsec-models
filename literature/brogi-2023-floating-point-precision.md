---
title: "On floating point precision in computational fluid dynamics using OpenFOAM"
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
reference_key: "brogi-2023-floating-point-precision"
---
# On floating point precision in computational fluid dynamics using OpenFOAM

This record registers and evaluates *On floating point precision in computational fluid dynamics using OpenFOAM* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brogi, F., Bnà, S., Boga, G., Amati, G., Ongaro, T. E., & Cerminara, M. (2023). *On floating point precision in computational fluid dynamics using OpenFOAM*. Future Generation Computer Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.future.2023.10.006).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brogi-2023-floating-point-precision",
  "type": "article-journal",
  "title": "On floating point precision in computational fluid dynamics using OpenFOAM",
  "author": [
    {
      "given": "Federico",
      "family": "Brogi"
    },
    {
      "given": "S.",
      "family": "Bn\u00e0"
    },
    {
      "given": "G.",
      "family": "Boga"
    },
    {
      "given": "Giorgio",
      "family": "Amati"
    },
    {
      "given": "Tomaso Esposti",
      "family": "Ongaro"
    },
    {
      "given": "Matteo",
      "family": "Cerminara"
    }
  ],
  "container-title": "Future Generation Computer Systems",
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
  "URL": "https://doi.org/10.1016/j.future.2023.10.006",
  "DOI": "10.1016/j.future.2023.10.006"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.future.2023.10.006`, arXiv `2209.06105`, OpenAlex `W4387676057`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `34` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ff81f3634cf91f40abc13b5ba8b4d6bde71951f7502fc6294901cd91ccf299ef`) are staged outside version control under gitignored `literature/downloads/metadata/brogi-2023-floating-point-precision.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
