---
title: "OuroborosBEM: a fast multi-GPU microscopic Monte Carlo simulation for gaseous detectors and charged particle dynamics"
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
reference_key: "quemener-2022-ouroborosbem-fast-multi"
---
# OuroborosBEM: a fast multi-GPU microscopic Monte Carlo simulation for gaseous detectors and charged particle dynamics

This record registers and evaluates *OuroborosBEM: a fast multi-GPU microscopic Monte Carlo simulation for gaseous detectors and charged particle dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Quemener, G., & Salvador, S. (2022). *OuroborosBEM: a fast multi-GPU microscopic Monte Carlo simulation for gaseous detectors and charged particle dynamics*. Journal of Instrumentation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1088/1748-0221/17/01/p01020).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "quemener-2022-ouroborosbem-fast-multi",
  "type": "article-journal",
  "title": "OuroborosBEM: a fast multi-GPU microscopic Monte Carlo simulation for gaseous detectors and charged particle dynamics",
  "author": [
    {
      "given": "Gilles",
      "family": "Quemener"
    },
    {
      "given": "S.",
      "family": "Salvador"
    }
  ],
  "container-title": "Journal of Instrumentation",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1088/1748-0221/17/01/p01020",
  "DOI": "10.1088/1748-0221/17/01/p01020"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1088/1748-0221/17/01/p01020`, arXiv `2110.09214`, OpenAlex `W3206661343`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `89a49c36a4102dd7ebff9f261893cebcb210f0d44d4df751c599cf70ce03c94d`) are staged outside version control under gitignored `literature/downloads/metadata/quemener-2022-ouroborosbem-fast-multi.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
