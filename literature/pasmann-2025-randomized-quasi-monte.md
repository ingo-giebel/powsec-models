---
title: "Randomized Quasi-Monte Carlo Sampling in the Random Ray Method for Neutron Transport Simulations"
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
reference_key: "pasmann-2025-randomized-quasi-monte"
---
# Randomized Quasi-Monte Carlo Sampling in the Random Ray Method for Neutron Transport Simulations

This record registers and evaluates *Randomized Quasi-Monte Carlo Sampling in the Random Ray Method for Neutron Transport Simulations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pasmann, S., & Tramm, J. (2025). *Randomized Quasi-Monte Carlo Sampling in the Random Ray Method for Neutron Transport Simulations*. International Conference on Mathematics and Computational Methods Applied to Nuclear Science and Engineering (M&C). Retrieved December 7, 2026, from [primary source](https://doi.org/10.13182/mc25-47259).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pasmann-2025-randomized-quasi-monte",
  "type": "article-journal",
  "title": "Randomized Quasi-Monte Carlo Sampling in the Random Ray Method for Neutron Transport Simulations",
  "author": [
    {
      "given": "Samuel",
      "family": "Pasmann"
    },
    {
      "given": "John",
      "family": "Tramm"
    }
  ],
  "container-title": "International Conference on Mathematics and Computational Methods Applied to Nuclear Science and Engineering (M&C)",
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
  "URL": "https://doi.org/10.13182/mc25-47259",
  "DOI": "10.13182/mc25-47259"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.13182/mc25-47259`, arXiv `2501.06150`, OpenAlex `W4406319351`). Inspected abstract and bibliographic scope (1024 characters of registry abstract text; `3` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `966112` bytes, SHA-256 `34b415bcd812ed81de234c74dc59d6b563469227f84a98f8e3a87a40bcdeac5e`) and full registry metadata snapshot (SHA-256 `7570dad4c6db1f627b624f55b50fd8276fa5d2b087a4b04a5d19913d230a4bc8`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
