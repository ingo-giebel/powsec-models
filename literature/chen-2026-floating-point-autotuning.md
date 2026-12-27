---
title: "Floating-point autotuning with customized precisions"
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
reference_key: "chen-2026-floating-point-autotuning"
---
# Floating-point autotuning with customized precisions

This record registers and evaluates *Floating-point autotuning with customized precisions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, X., Jézéquel, F., & Hilaire, T. (2026). *Floating-point autotuning with customized precisions*. ACM Transactions on Mathematical Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3862629).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2026-floating-point-autotuning",
  "type": "article-journal",
  "title": "Floating-point autotuning with customized precisions",
  "author": [
    {
      "given": "Xinye",
      "family": "Chen"
    },
    {
      "given": "Fabienne",
      "family": "J\u00e9z\u00e9quel"
    },
    {
      "given": "Thibault",
      "family": "Hilaire"
    }
  ],
  "container-title": "ACM Transactions on Mathematical Software",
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
  "URL": "https://doi.org/10.1145/3862629",
  "DOI": "10.1145/3862629"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3862629`, arXiv `2606.08339`, OpenAlex `W7163985678`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `12672424` bytes, SHA-256 `bf5763d71eb93a51c5674b73b3dba2935333618d546dad769fef4d0d9a272858`) and full registry metadata snapshot (SHA-256 `404a166ec0c36df39d2590b18c28f06d7f5dd9cdb9db4d7224c904093047bb14`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
