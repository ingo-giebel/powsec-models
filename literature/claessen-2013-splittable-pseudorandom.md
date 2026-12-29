---
title: "Splittable pseudorandom number generators using cryptographic hashing"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "claessen-2013-splittable-pseudorandom"
---
# Splittable pseudorandom number generators using cryptographic hashing

This record registers and evaluates *Splittable pseudorandom number generators using cryptographic hashing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Claessen, K., & Pałka, M. H. (2013). *Splittable pseudorandom number generators using cryptographic hashing*. International Symposium on Haskell. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2503778.2503784).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "claessen-2013-splittable-pseudorandom",
  "type": "paper-conference",
  "title": "Splittable pseudorandom number generators using cryptographic hashing",
  "author": [
    {
      "given": "Koen",
      "family": "Claessen"
    },
    {
      "given": "Micha\u0142 H.",
      "family": "Pa\u0142ka"
    }
  ],
  "container-title": "International Symposium on Haskell",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1145/2503778.2503784",
  "DOI": "10.1145/2503778.2503784"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2503778.2503784`, OpenAlex `W2138018877`). Inspected abstract and bibliographic scope (820 characters of registry abstract text; `26` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `513204` bytes, SHA-256 `187ef8b25e56d040d8638e7b3e5150a30f4b312daa409bdbb14f836c873caa72`) and full registry metadata snapshot (SHA-256 `c3a2f582dfec9b0e84c003ab1d749e0ad62f9d2f034f672b09765ea6e9798204`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Claessen & Palka ICFP'13 cryptographic tree-structured splittable pseudorandomness proof. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
