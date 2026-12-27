---
title: "How citation distortions create unfounded authority: analysis of a citation network"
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
reference_key: "greenberg-2009-how-citation-distortions"
---
# How citation distortions create unfounded authority: analysis of a citation network

This record registers and evaluates *How citation distortions create unfounded authority: analysis of a citation network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Greenberg, S. A. (2009). *How citation distortions create unfounded authority: analysis of a citation network*. BMJ. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1136/bmj.b2680).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "greenberg-2009-how-citation-distortions",
  "type": "article-journal",
  "title": "How citation distortions create unfounded authority: analysis of a citation network",
  "author": [
    {
      "given": "Steven A.",
      "family": "Greenberg"
    }
  ],
  "container-title": "BMJ",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1136/bmj.b2680",
  "DOI": "10.1136/bmj.b2680"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1136/bmj.b2680`, OpenAlex `W2023155726`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `601` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `17c7eb7b44e1160fddb208d0e77df3b15bfda5e91e7febdc95274293048fcdb6`) are staged outside version control under gitignored `literature/downloads/metadata/greenberg-2009-how-citation-distortions.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Greenberg (2009) BMJ empirical analysis of citation distortion and unfounded claim amplification. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
