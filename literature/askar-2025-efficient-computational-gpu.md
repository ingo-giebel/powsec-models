---
title: "EFFICIENT COMPUTATIONAL APPROACHES TO GPU-BASED MONTE CARLO RADIATION TRANSPORT"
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
reference_key: "askar-2025-efficient-computational-gpu"
---
# EFFICIENT COMPUTATIONAL APPROACHES TO GPU-BASED MONTE CARLO RADIATION TRANSPORT

This record registers and evaluates *EFFICIENT COMPUTATIONAL APPROACHES TO GPU-BASED MONTE CARLO RADIATION TRANSPORT* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Askar, T. (2025). *EFFICIENT COMPUTATIONAL APPROACHES TO GPU-BASED MONTE CARLO RADIATION TRANSPORT*. Nazarbayev University Repository (Nazarbayev University). Retrieved December 7, 2026, from [primary source](https://doi.org/10.5281/zenodo.24445055).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "askar-2025-efficient-computational-gpu",
  "type": "article-journal",
  "title": "EFFICIENT COMPUTATIONAL APPROACHES TO GPU-BASED MONTE CARLO RADIATION TRANSPORT",
  "author": [
    {
      "given": "Tair",
      "family": "Askar"
    }
  ],
  "container-title": "Nazarbayev University Repository (Nazarbayev University)",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.5281/zenodo.24445055",
  "DOI": "10.5281/zenodo.24445055"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5281/zenodo.24445055`, OpenAlex `W7198682510`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0985ecc7b3ef440ecee6b6659e2cd772997e75ff42f723ae197a8e3e923ec156`) are staged outside version control under gitignored `literature/downloads/metadata/askar-2025-efficient-computational-gpu.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
