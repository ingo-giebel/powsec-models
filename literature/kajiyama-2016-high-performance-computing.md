---
title: "A high‐performance computing framework for Monte Carlo ocean color simulations"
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
reference_key: "kajiyama-2016-high-performance-computing"
---
# A high‐performance computing framework for Monte Carlo ocean color simulations

This record registers and evaluates *A high‐performance computing framework for Monte Carlo ocean color simulations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kajiyama, T., D’Alimonte, D., & Cunha, J. C. (2016). *A high‐performance computing framework for Monte Carlo ocean color simulations*. Concurrency and Computation Practice and Experience. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/cpe.3860).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kajiyama-2016-high-performance-computing",
  "type": "article-journal",
  "title": "A high\u2010performance computing framework for Monte Carlo ocean color simulations",
  "author": [
    {
      "given": "Tamito",
      "family": "Kajiyama"
    },
    {
      "given": "Davide",
      "family": "D\u2019Alimonte"
    },
    {
      "given": "Jos\u00e9 C.",
      "family": "Cunha"
    }
  ],
  "container-title": "Concurrency and Computation Practice and Experience",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1002/cpe.3860",
  "DOI": "10.1002/cpe.3860"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/cpe.3860`, OpenAlex `W2410778596`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a444b1fb5095587ca2f76b087faf176d6d3f80db096d11e4eecbc17391d584a0`) are staged outside version control under gitignored `literature/downloads/metadata/kajiyama-2016-high-performance-computing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
