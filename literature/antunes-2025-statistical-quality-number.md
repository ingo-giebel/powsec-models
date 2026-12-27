---
title: "Statistical Quality and Reproducibility of Pseudorandom Number Generators in Machine Learning Technologies"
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
reference_key: "antunes-2025-statistical-quality-number"
---
# Statistical Quality and Reproducibility of Pseudorandom Number Generators in Machine Learning Technologies

This record registers and evaluates *Statistical Quality and Reproducibility of Pseudorandom Number Generators in Machine Learning Technologies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Antunes, B. A. (2025). *Statistical Quality and Reproducibility of Pseudorandom Number Generators in Machine Learning Technologies*. International Journal of Data Informatics and Intelligent Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.59461/ijdiic.v4i3.214).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "antunes-2025-statistical-quality-number",
  "type": "article-journal",
  "title": "Statistical Quality and Reproducibility of Pseudorandom Number Generators in Machine Learning Technologies",
  "author": [
    {
      "given": "Benjamin A.",
      "family": "Antunes"
    }
  ],
  "container-title": "International Journal of Data Informatics and Intelligent Computing",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.59461/ijdiic.v4i3.214",
  "DOI": "10.59461/ijdiic.v4i3.214"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.59461/ijdiic.v4i3.214`, arXiv `2507.03007`, OpenAlex `W4413360123`). Inspected abstract and bibliographic scope (1197 characters of registry abstract text; `9` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `95b33a273e93fe690535189262ffb1da314748e5281a1adddb705bf12cf30492`) are staged outside version control under gitignored `literature/downloads/metadata/antunes-2025-statistical-quality-number.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
