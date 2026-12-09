---
title: "Optimization of artillery fire effectiveness using the Monte Carlo simulation method"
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
reference_key: "vajda-2026-optimization-artillery-fire"
---
# Optimization of artillery fire effectiveness using the Monte Carlo simulation method

This record registers and evaluates *Optimization of artillery fire effectiveness using the Monte Carlo simulation method* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vajda, M., Varecha, J., Šustr, M., Benko, L., & Drábek, J. (2026). *Optimization of artillery fire effectiveness using the Monte Carlo simulation method*. Array. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.array.2026.101492).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vajda-2026-optimization-artillery-fire",
  "type": "article-journal",
  "title": "Optimization of artillery fire effectiveness using the Monte Carlo simulation method",
  "author": [
    {
      "given": "Michal",
      "family": "Vajda"
    },
    {
      "given": "Jaroslav",
      "family": "Varecha"
    },
    {
      "given": "Michal",
      "family": "\u0160ustr"
    },
    {
      "given": "Luk\u00e1\u0161",
      "family": "Benko"
    },
    {
      "given": "Jan",
      "family": "Dr\u00e1bek"
    }
  ],
  "container-title": "Array",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.1016/j.array.2026.101492",
  "DOI": "10.1016/j.array.2026.101492"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.array.2026.101492`, OpenAlex `W7131363548`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7272b627e3e128f5c61af7e9463014f35084315c8e01b6790ae9efb96fca2b2d`) are staged outside version control under gitignored `literature/downloads/metadata/vajda-2026-optimization-artillery-fire.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
