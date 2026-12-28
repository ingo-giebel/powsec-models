---
title: "Multi-Memory Approach for Random Number Generators in FPGA"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "paschoalin-2026-multi-memory-approach"
---
# Multi-Memory Approach for Random Number Generators in FPGA

This record registers and evaluates *Multi-Memory Approach for Random Number Generators in FPGA* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Paschoalin, T. C. A., Quirino, T. M., & Andrade Filho, L. M. d. (2026). *Multi-Memory Approach for Random Number Generators in FPGA*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app16052537).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "paschoalin-2026-multi-memory-approach",
  "type": "article-journal",
  "title": "Multi-Memory Approach for Random Number Generators in FPGA",
  "author": [
    {
      "given": "Thiago Campos Ac\u00e1cio",
      "family": "Paschoalin"
    },
    {
      "given": "Tiago Motta",
      "family": "Quirino"
    },
    {
      "given": "Luciano Manh\u00e3es de",
      "family": "Andrade Filho"
    }
  ],
  "container-title": "Applied Sciences",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.3390/app16052537",
  "DOI": "10.3390/app16052537"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app16052537`, OpenAlex `W7134056114`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4b6873a51337a0b52ac21e783e7d2aa9dbf2aae403a92e35d59c27b70de12e8a`) are staged outside version control under gitignored `literature/downloads/metadata/paschoalin-2026-multi-memory-approach.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
