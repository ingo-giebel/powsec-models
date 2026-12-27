---
title: "A comprehensive review of quantum random number generators: concepts, classification and the origin of randomness"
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
reference_key: "mannalath-2023-comprehensive-review-random"
---
# A comprehensive review of quantum random number generators: concepts, classification and the origin of randomness

This record registers and evaluates *A comprehensive review of quantum random number generators: concepts, classification and the origin of randomness* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mannalath, V., Mishra, S., & Pathak, A. (2023). *A comprehensive review of quantum random number generators: concepts, classification and the origin of randomness*. Quantum Information Processing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s11128-023-04175-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mannalath-2023-comprehensive-review-random",
  "type": "article-journal",
  "title": "A comprehensive review of quantum random number generators: concepts, classification and the origin of randomness",
  "author": [
    {
      "given": "Vaisakh",
      "family": "Mannalath"
    },
    {
      "given": "Sandeep",
      "family": "Mishra"
    },
    {
      "given": "Anirban",
      "family": "Pathak"
    }
  ],
  "container-title": "Quantum Information Processing",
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
  "URL": "https://doi.org/10.1007/s11128-023-04175-y",
  "DOI": "10.1007/s11128-023-04175-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s11128-023-04175-y`, arXiv `2203.00261`, OpenAlex `W4389681520`). Inspected registry bibliographic record, venue classification, and citation metadata (`195` recorded citations at verification). A verified local artifact (`application/pdf`, `1565126` bytes, SHA-256 `3d94829e784f7e0d1ff370a81b5c3621628f880b6bc4cd4daea7c7ecda542cae`) and full registry metadata snapshot (SHA-256 `745f610717cb3f087326d8b5f78763a93f055fb7a928d73b8efc51eca3a68e24`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `23/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
