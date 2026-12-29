---
title: "Parallel random numbers: as easy as 1, 2, 3"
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
reference_key: "salmon-2011-parallel-random-numbers"
---
# Parallel random numbers: as easy as 1, 2, 3

This record registers and evaluates *Parallel random numbers: as easy as 1, 2, 3* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Salmon, J. K., Moraes, M. A., Dror, R. O., & Shaw, D. E. (2011). *Parallel random numbers: as easy as 1, 2, 3*. International Conference for High Performance Computing, Networking, Storage and Analysis (SC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2063384.2063405).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "salmon-2011-parallel-random-numbers",
  "type": "paper-conference",
  "title": "Parallel random numbers: as easy as 1, 2, 3",
  "author": [
    {
      "given": "John K.",
      "family": "Salmon"
    },
    {
      "given": "Mark A.",
      "family": "Moraes"
    },
    {
      "given": "Ron O.",
      "family": "Dror"
    },
    {
      "given": "David Elliot",
      "family": "Shaw"
    }
  ],
  "container-title": "International Conference for High Performance Computing, Networking, Storage and Analysis (SC)",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1145/2063384.2063405",
  "DOI": "10.1145/2063384.2063405"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2063384.2063405`, OpenAlex `W2075075402`). Inspected abstract and bibliographic scope (1073 characters of registry abstract text; `416` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a13a9d6c84d19010f926fcbe8785eaa793036d3ab5a2dfa38bb5f3eff59df065`) are staged outside version control under gitignored `literature/downloads/metadata/salmon-2011-parallel-random-numbers.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Salmon et al. (2011) SC11 Random123 keyed counter-based PRNG design motivating (path,stage,step) ChaCha20. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
