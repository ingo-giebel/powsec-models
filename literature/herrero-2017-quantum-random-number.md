---
title: "Quantum random number generators"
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
reference_key: "herrero-2017-quantum-random-number"
---
# Quantum random number generators

This record registers and evaluates *Quantum random number generators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Herrero-Collantes, M., & García-Escartín, J. C. (2017). *Quantum random number generators*. Reviews of Modern Physics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1103/revmodphys.89.015004).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "herrero-2017-quantum-random-number",
  "type": "article-journal",
  "title": "Quantum random number generators",
  "author": [
    {
      "given": "Miguel",
      "family": "Herrero-Collantes"
    },
    {
      "given": "Juan Carlos",
      "family": "Garc\u00eda-Escart\u00edn"
    }
  ],
  "container-title": "Reviews of Modern Physics",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1103/revmodphys.89.015004",
  "DOI": "10.1103/revmodphys.89.015004"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1103/revmodphys.89.015004`, arXiv `1604.03304`, OpenAlex `W2988683112`). Inspected abstract and bibliographic scope (463 characters of registry abstract text; `1012` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `761992` bytes, SHA-256 `003837ec1ea7c5f4981df75d0ee5736213aa05259bd4932a151fef1abdb9778a`) and full registry metadata snapshot (SHA-256 `c0f6b7631a20f6ab4770c7fad53094de63dc293b77c1850bd77682a7e2b5a6e4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `84/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
