---
title: "Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "matsumoto-1998-mersenne-twister-623"
---
# Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator

This record registers and evaluates *Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Matsumoto, M., & Nishimura, T. (1998). *Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator*. ACM Transactions on Modeling and Computer Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/272991.272995).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "matsumoto-1998-mersenne-twister-623",
  "type": "article-journal",
  "title": "Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator",
  "author": [
    {
      "given": "Makoto",
      "family": "Matsumoto"
    },
    {
      "given": "Takuji",
      "family": "Nishimura"
    }
  ],
  "container-title": "ACM Transactions on Modeling and Computer Simulation",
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
  "URL": "https://doi.org/10.1145/272991.272995",
  "DOI": "10.1145/272991.272995"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/272991.272995`, OpenAlex `W2095595785`). Inspected abstract and bibliographic scope (1012 characters of registry abstract text; `7320` recorded scholarly citations at verification). A verified local artifact (`text/html`, `719722` bytes, SHA-256 `4f09f9fa80d56d034b6cd34a7c2333a88e923695e003afcc0da18cf8432c7b93`) and full registry metadata snapshot (SHA-256 `dbd30712654c5d27a3ba2d057184235ddbb27995342a6b4f3b9bb3f0a75bd401`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier C** (composite score `56/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Matsumoto & Nishimura (1998) MT19937 evaluated as rejected non-counter stateful PRNG alternative. Methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
