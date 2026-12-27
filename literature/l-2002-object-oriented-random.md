---
title: "An Object-Oriented Random-Number Package with Many Long Streams and Substreams"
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
reference_key: "l-2002-object-oriented-random"
---
# An Object-Oriented Random-Number Package with Many Long Streams and Substreams

This record registers and evaluates *An Object-Oriented Random-Number Package with Many Long Streams and Substreams* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P., Simard, R., Chen, E. J., & Kelton, W. D. (2002). *An Object-Oriented Random-Number Package with Many Long Streams and Substreams*. Operations Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/opre.50.6.1073.358).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2002-object-oriented-random",
  "type": "article-journal",
  "title": "An Object-Oriented Random-Number Package with Many Long Streams and Substreams",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Richard",
      "family": "Simard"
    },
    {
      "given": "E. Jack",
      "family": "Chen"
    },
    {
      "given": "W. David",
      "family": "Kelton"
    }
  ],
  "container-title": "Operations Research",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.1287/opre.50.6.1073.358",
  "DOI": "10.1287/opre.50.6.1073.358"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/opre.50.6.1073.358`, OpenAlex `W2142857718`). Inspected abstract and bibliographic scope (816 characters of registry abstract text; `392` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `dd54dc77e0156c81565cf9f43e39b499b5624cb5fb2f5512914221be84f634ff`) are staged outside version control under gitignored `literature/downloads/metadata/l-2002-object-oriented-random.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: L'Ecuyer et al. (2002) Operations Research multiple independent streams and substreams PRNG architecture. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
