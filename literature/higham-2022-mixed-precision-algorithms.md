---
title: "Mixed precision algorithms in numerical linear algebra"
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
reference_key: "higham-2022-mixed-precision-algorithms"
---
# Mixed precision algorithms in numerical linear algebra

This record registers and evaluates *Mixed precision algorithms in numerical linear algebra* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Higham, N. J., & Mary, T. (2022). *Mixed precision algorithms in numerical linear algebra*. Acta Numerica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1017/s0962492922000022).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "higham-2022-mixed-precision-algorithms",
  "type": "article-journal",
  "title": "Mixed precision algorithms in numerical linear algebra",
  "author": [
    {
      "given": "Nicholas J.",
      "family": "Higham"
    },
    {
      "given": "Th\u00e9o",
      "family": "Mary"
    }
  ],
  "container-title": "Acta Numerica",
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
  "URL": "https://doi.org/10.1017/s0962492922000022",
  "DOI": "10.1017/s0962492922000022"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1017/s0962492922000022`, OpenAlex `W4281657881`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `299` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `712704` bytes, SHA-256 `37f321bf8375f88ca959273bb79dad3b975959bec339b13a8da58a0151250eb8`) and full registry metadata snapshot (SHA-256 `34406a6944e8a159024e1969edf66a541b01088281a08be6aebc45479a2decd0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
