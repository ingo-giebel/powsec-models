---
title: "Random number generation with multiple streams for sequential and parallel computing"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "l-2015-random-number-generation"
---
# Random number generation with multiple streams for sequential and parallel computing

This record registers and evaluates *Random number generation with multiple streams for sequential and parallel computing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P. (2015). *Random number generation with multiple streams for sequential and parallel computing*. Winter Simulation Conference. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/wsc.2015.7408151).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2015-random-number-generation",
  "type": "paper-conference",
  "title": "Random number generation with multiple streams for sequential and parallel computing",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    }
  ],
  "container-title": "Winter Simulation Conference",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1109/wsc.2015.7408151",
  "DOI": "10.1109/wsc.2015.7408151"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/wsc.2015.7408151`, OpenAlex `W2289953387`). Inspected abstract and bibliographic scope (530 characters of registry abstract text; `43` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `7d7f0e250f68bf36cd45c51d94d36b9a187548e6a85713cb6a81a6cf56cccf5d`) are staged outside version control under gitignored `literature/downloads/metadata/l-2015-random-number-generation.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
