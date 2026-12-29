---
title: "NSan: a floating-point numerical sanitizer"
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
reference_key: "courbet-2021-nsan-floating-point"
---
# NSan: a floating-point numerical sanitizer

This record registers and evaluates *NSan: a floating-point numerical sanitizer* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Courbet, C. (2021). *NSan: a floating-point numerical sanitizer*. ACM SIGPLAN International Conference on Compiler Construction (CC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3446804.3446848).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "courbet-2021-nsan-floating-point",
  "type": "paper-conference",
  "title": "NSan: a floating-point numerical sanitizer",
  "author": [
    {
      "given": "Cl\u00e9ment",
      "family": "Courbet"
    }
  ],
  "container-title": "ACM SIGPLAN International Conference on Compiler Construction (CC)",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3446804.3446848",
  "DOI": "10.1145/3446804.3446848"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3446804.3446848`, arXiv `2102.12782`, OpenAlex `W3132423164`). Inspected abstract and bibliographic scope (1011 characters of registry abstract text; `25` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `731887fec1fad6374e0f20072d47e14b7510d51cf4227e438b1697740be5a4ca`) are staged outside version control under gitignored `literature/downloads/metadata/courbet-2021-nsan-floating-point.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
