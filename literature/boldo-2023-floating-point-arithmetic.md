---
title: "Floating-point arithmetic"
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
reference_key: "boldo-2023-floating-point-arithmetic"
---
# Floating-point arithmetic

This record registers and evaluates *Floating-point arithmetic* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Boldo, S., Jeannerod, C., Melquiond, G., & Muller, J. (2023). *Floating-point arithmetic*. Acta Numerica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1017/s0962492922000101).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "boldo-2023-floating-point-arithmetic",
  "type": "article-journal",
  "title": "Floating-point arithmetic",
  "author": [
    {
      "given": "Sylvie",
      "family": "Boldo"
    },
    {
      "given": "Claude-Pierre",
      "family": "Jeannerod"
    },
    {
      "given": "Guillaume",
      "family": "Melquiond"
    },
    {
      "given": "Jean\u2010Michel",
      "family": "Muller"
    }
  ],
  "container-title": "Acta Numerica",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1017/s0962492922000101",
  "DOI": "10.1017/s0962492922000101"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1017/s0962492922000101`, OpenAlex `W4376144198`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `53` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `891616` bytes, SHA-256 `32a278c22e5a23ce313aa0a6e068f98f4ec79a9ee1e5f466996c5fd3e98af179`) and full registry metadata snapshot (SHA-256 `4f0dd02bb80e586ee9c391a4f6ecf0c64675b716e5ab7f4ebe884987b61bb69b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
