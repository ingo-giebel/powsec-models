---
title: "PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "oneill-2014-pcg-family-simple"
---
# PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation

This record registers and evaluates *PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

O'Neill, M. E. (2014). *PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation*. Harvey Mudd College Computer Science Technical Report HMC-CS-2014-0905. Retrieved December 7, 2026, from [primary source](https://www.pcg-random.org/pdf/hmc-cs-2014-0905.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "oneill-2014-pcg-family-simple",
  "type": "report",
  "title": "PCG: A Family of Simple Fast Space-Efficient Statistically Good Algorithms for Random Number Generation",
  "author": [
    {
      "given": "Melissa E.",
      "family": "O'Neill"
    }
  ],
  "container-title": "Harvey Mudd College Computer Science Technical Report HMC-CS-2014-0905",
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
  "URL": "https://www.pcg-random.org/pdf/hmc-cs-2014-0905.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Technical Report` (canonical URL `https://www.pcg-random.org/pdf/hmc-cs-2014-0905.pdf`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Technical Report; technical report without a resolvable citation-index entry, `n/a` scholarly citation-index count, authority scored by deployment and canonical-anchor status). A verified local artifact (`application/pdf`, `2326958` bytes, SHA-256 `7e516ebe5de1a2c6d3ed16cc76e7b5cd5d501fbc7faeeb7bd7ff0cbc699ed7dd`) and full registry metadata snapshot (SHA-256 `702a7da94f2739c426b0d95ed8bf1cc0c0a2861d038c0aebad75f5e37dd99ed3`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Permuted congruential generator (PCG) specification; documents why SeedableRng::seed-from-u64 acts as a 64-bit PCG expander rather than a collision-resistant key-derivation function, motivating domain-separated 256-bit hashing of (master-seed, path, stage, step) into ChaCha20 keys. Source-specific methodological boundary: Permuted congruential PRNG technical specification underlying rand_core::SeedableRng::seed_from_u64 key expansion; collapses seed entropy to 64 bits and is explicitly forbidden for deriving 256-bit (master_seed, path, stage, step) ChaCha20 simulation keys.
