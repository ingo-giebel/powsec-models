---
title: "Mersenne twister: a 623-dimensionally equidistributed uniform pseudo-random number generator"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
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

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/272991.272995`, OpenAlex `W2095595785`). Inspected abstract and bibliographic scope (1012 characters of registry abstract text; `7320` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `19a011c1eb24271d9370ff55990cc9051ca655a95f55b8ca44cdd4f5e9e662ab`) are staged outside version control under gitignored `literature/downloads/metadata/matsumoto-1998-mersenne-twister-623.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed.

## 4. Project use and limits

Assigned evaluation status **Tier C** (composite score `56/100`: methodological rigor `22/25`, coupled-model relevance `4/25`, citation authority `20/25`, openness and reproducibility `10/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Matsumoto & Nishimura (1998) MT19937 evaluated as rejected non-counter stateful PRNG alternative. Source-specific methodological boundary: Rejected stateful 624-word F2-linear PRNG baseline (MT19937); lacks cryptographic unpredictability and O(1) counter-addressed substream seeking, and is retained solely as a Tier C negative comparator against counter-based ChaCha20Rng.
