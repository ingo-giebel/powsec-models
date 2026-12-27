---
title: "Fast splittable pseudorandom number generators"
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
reference_key: "jr-2014-fast-splittable-pseudorandom"
---
# Fast splittable pseudorandom number generators

This record registers and evaluates *Fast splittable pseudorandom number generators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Steele, G. L., Jr., Lea, D., & Flood, C. H. (2014). *Fast splittable pseudorandom number generators*. Conference on Object-Oriented Programming Systems, Languages, and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/2660193.2660195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jr-2014-fast-splittable-pseudorandom",
  "type": "paper-conference",
  "title": "Fast splittable pseudorandom number generators",
  "author": [
    {
      "given": "Guy L.",
      "family": "Steele",
      "suffix": "Jr."
    },
    {
      "given": "Doug",
      "family": "Lea"
    },
    {
      "given": "Christine H.",
      "family": "Flood"
    }
  ],
  "container-title": "Conference on Object-Oriented Programming Systems, Languages, and Applications",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.1145/2660193.2660195",
  "DOI": "10.1145/2660193.2660195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/2660193.2660195`, OpenAlex `W2011998344`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `67` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `36cf60974b6c8031fad05836ff93610cb7348b5bdf1cd80c20c73a501117422e`) are staged outside version control under gitignored `literature/downloads/metadata/jr-2014-fast-splittable-pseudorandom.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Steele-Lea-Flood OOPSLA'14 SplitMix fast splittable pseudorandom number generators. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
