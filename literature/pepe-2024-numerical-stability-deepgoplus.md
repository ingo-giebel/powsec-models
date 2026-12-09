---
title: "Numerical stability of DeepGOPlus inference"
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
reference_key: "pepe-2024-numerical-stability-deepgoplus"
---
# Numerical stability of DeepGOPlus inference

This record registers and evaluates *Numerical stability of DeepGOPlus inference* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pepe, I. G., Chatelain, Y., Kiar, G., & Glatard, T. (2024). *Numerical stability of DeepGOPlus inference*. PLoS ONE. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pone.0296725).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pepe-2024-numerical-stability-deepgoplus",
  "type": "article-journal",
  "title": "Numerical stability of DeepGOPlus inference",
  "author": [
    {
      "given": "In\u00e9s Gonzalez",
      "family": "Pepe"
    },
    {
      "given": "Yohan",
      "family": "Chatelain"
    },
    {
      "given": "Gregory",
      "family": "Kiar"
    },
    {
      "given": "Tristan",
      "family": "Glatard"
    }
  ],
  "container-title": "PLoS ONE",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1371/journal.pone.0296725",
  "DOI": "10.1371/journal.pone.0296725"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pone.0296725`, arXiv `2212.06361`, OpenAlex `W4391324037`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `89e89143276250908682bc5dac2670cb0f65bccca79312b7eafcdf9dfb043b3e`) are staged outside version control under gitignored `literature/downloads/metadata/pepe-2024-numerical-stability-deepgoplus.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
