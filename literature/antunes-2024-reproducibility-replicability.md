---
title: "Reproducibility, Replicability and Repeatability: A survey of reproducible research with a focus on high performance computing"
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
reference_key: "antunes-2024-reproducibility-replicability"
---
# Reproducibility, Replicability and Repeatability: A survey of reproducible research with a focus on high performance computing

This record registers and evaluates *Reproducibility, Replicability and Repeatability: A survey of reproducible research with a focus on high performance computing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Antunes, B. A., & Hill, D. R. (2024). *Reproducibility, Replicability and Repeatability: A survey of reproducible research with a focus on high performance computing*. Computer Science Review. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.cosrev.2024.100655).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "antunes-2024-reproducibility-replicability",
  "type": "article-journal",
  "title": "Reproducibility, Replicability and Repeatability: A survey of reproducible research with a focus on high performance computing",
  "author": [
    {
      "given": "Benjamin A.",
      "family": "Antunes"
    },
    {
      "given": "David R.C.",
      "family": "Hill"
    }
  ],
  "container-title": "Computer Science Review",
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
  "URL": "https://doi.org/10.1016/j.cosrev.2024.100655",
  "DOI": "10.1016/j.cosrev.2024.100655"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.cosrev.2024.100655`, arXiv `2402.07530`, OpenAlex `W4391740237`). Inspected registry bibliographic record, venue classification, and citation metadata (`83` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `848430f7325538d95281aa60f3864674c0b67c50e3cae1442c9ceb8c7620dc66`) are staged outside version control under gitignored `literature/downloads/metadata/antunes-2024-reproducibility-replicability.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
