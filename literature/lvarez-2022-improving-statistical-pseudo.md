---
title: "Improving the Statistical Qualities of Pseudo Random Number Generators"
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
reference_key: "lvarez-2022-improving-statistical-pseudo"
---
# Improving the Statistical Qualities of Pseudo Random Number Generators

This record registers and evaluates *Improving the Statistical Qualities of Pseudo Random Number Generators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Álvarez, R., Martinez, F., & Zamora, A. (2022). *Improving the Statistical Qualities of Pseudo Random Number Generators*. Symmetry. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/sym14020269).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lvarez-2022-improving-statistical-pseudo",
  "type": "article-journal",
  "title": "Improving the Statistical Qualities of Pseudo Random Number Generators",
  "author": [
    {
      "given": "Rafael",
      "family": "\u00c1lvarez"
    },
    {
      "given": "Francisco-Miguel",
      "family": "Martinez"
    },
    {
      "given": "Antonio",
      "family": "Zamora"
    }
  ],
  "container-title": "Symmetry",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.3390/sym14020269",
  "DOI": "10.3390/sym14020269"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/sym14020269`, OpenAlex `W4210603079`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `23` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cfca54fd5d1a723479029c04623a8d0800e9266f546296e8ca1e6815882e48cc`) are staged outside version control under gitignored `literature/downloads/metadata/lvarez-2022-improving-statistical-pseudo.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
