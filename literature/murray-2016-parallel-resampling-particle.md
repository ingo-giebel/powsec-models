---
title: "Parallel Resampling in the Particle Filter"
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
reference_key: "murray-2016-parallel-resampling-particle"
---
# Parallel Resampling in the Particle Filter

This record registers and evaluates *Parallel Resampling in the Particle Filter* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Murray, L. M., Lee, A., & Jacob, P. E. (2016). *Parallel Resampling in the Particle Filter*. Journal of Computational and Graphical Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/10618600.2015.1062015).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "murray-2016-parallel-resampling-particle",
  "type": "article-journal",
  "title": "Parallel Resampling in the Particle Filter",
  "author": [
    {
      "given": "Lawrence M.",
      "family": "Murray"
    },
    {
      "given": "Anthony",
      "family": "Lee"
    },
    {
      "given": "Pierre E.",
      "family": "Jacob"
    }
  ],
  "container-title": "Journal of Computational and Graphical Statistics",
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
  "URL": "https://doi.org/10.1080/10618600.2015.1062015",
  "DOI": "10.1080/10618600.2015.1062015"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/10618600.2015.1062015`, arXiv `1301.4019`, OpenAlex `W1932940155`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `196` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `789634` bytes, SHA-256 `6e0f4079384e01c67f5ff0715728fa407054a3d82bed88da1e412ce2714d1db3`) and full registry metadata snapshot (SHA-256 `ed1dca180af93018e3cf0e48e16cbed456e20f09988b38ad82151a9e69d7573d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
