---
title: "Parallel Reproducible Summation"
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
reference_key: "demmel-2014-parallel-reproducible-summation"
---
# Parallel Reproducible Summation

This record registers and evaluates *Parallel Reproducible Summation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Demmel, J. W., & Nguyen, H. D. (2015). *Parallel Reproducible Summation*. IEEE Transactions on Computers, *64*(7), 2060-2070. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tc.2014.2345391).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "demmel-2014-parallel-reproducible-summation",
  "type": "article-journal",
  "title": "Parallel Reproducible Summation",
  "author": [
    {
      "given": "James Weldon",
      "family": "Demmel"
    },
    {
      "given": "Hong Diep",
      "family": "Nguyen"
    }
  ],
  "container-title": "IEEE Transactions on Computers",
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
  "URL": "https://doi.org/10.1109/tc.2014.2345391",
  "DOI": "10.1109/tc.2014.2345391",
  "volume": "64",
  "issue": "7",
  "page": "2060-2070"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tc.2014.2345391`, OpenAlex `W2069000895`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `86` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f94b762c058844464101558b844c4fbb8d885e1f1d67150f1e3ad1a6dd9e7bba`) are staged outside version control under gitignored `literature/downloads/metadata/demmel-2014-parallel-reproducible-summation.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Demmel & Nguyen (IEEE Trans. Computers 2015; conference precursor at ARITH 2013, DOI 10.1109/arith.2013.9) order-invariant reproducible floating-point summation algorithms eliminating parallel reduction drift. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
