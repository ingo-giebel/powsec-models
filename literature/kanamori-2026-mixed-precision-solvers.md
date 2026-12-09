---
title: "Mixed precision solvers with half-precision floating point numbers for Lattice QCD on A64FX processor"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kanamori-2026-mixed-precision-solvers"
---
# Mixed precision solvers with half-precision floating point numbers for Lattice QCD on A64FX processor

This record registers and evaluates *Mixed precision solvers with half-precision floating point numbers for Lattice QCD on A64FX processor* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kanamori, I., Matsufuru, H., Aoyama, T., Kanaya, K., Namekawa, Y., Nemura, H., & Nitadori, K. (2026). *Mixed precision solvers with half-precision floating point numbers for Lattice QCD on A64FX processor*. Scholarly Publication. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3784828.3785398).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kanamori-2026-mixed-precision-solvers",
  "type": "article-journal",
  "title": "Mixed precision solvers with half-precision floating point numbers for Lattice QCD on A64FX processor",
  "author": [
    {
      "given": "Issaku",
      "family": "Kanamori"
    },
    {
      "given": "Hideo",
      "family": "Matsufuru"
    },
    {
      "given": "Tatsumi",
      "family": "Aoyama"
    },
    {
      "given": "K.",
      "family": "Kanaya"
    },
    {
      "given": "Yusuke",
      "family": "Namekawa"
    },
    {
      "given": "Hidekatsu",
      "family": "Nemura"
    },
    {
      "given": "Keigo",
      "family": "Nitadori"
    }
  ],
  "container-title": "Scholarly Publication",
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
  "URL": "https://doi.org/10.1145/3784828.3785398",
  "DOI": "10.1145/3784828.3785398"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3784828.3785398`, arXiv `2602.14450`, OpenAlex `W7125379529`). Inspected abstract and bibliographic scope (930 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `462ad709e69b964c4232216eff0cad090e7e9cfbbcba133c49c9963455797c2a`) are staged outside version control under gitignored `literature/downloads/metadata/kanamori-2026-mixed-precision-solvers.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
