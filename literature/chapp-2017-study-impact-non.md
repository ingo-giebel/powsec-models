---
title: "Study of the impact of non-determinism on numerical reproducibility and debugging at the exascale"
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
reference_key: "chapp-2017-study-impact-non"
---
# Study of the impact of non-determinism on numerical reproducibility and debugging at the exascale

This record registers and evaluates *Study of the impact of non-determinism on numerical reproducibility and debugging at the exascale* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chapp, D. (2017). *Study of the impact of non-determinism on numerical reproducibility and debugging at the exascale* [Master's thesis, University of Delaware]. Retrieved December 7, 2026, from [primary source](https://doi.org/10.58088/1svd-2v91).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chapp-2017-study-impact-non",
  "type": "thesis",
  "title": "Study of the impact of non-determinism on numerical reproducibility and debugging at the exascale",
  "author": [
    {
      "given": "Dylan",
      "family": "Chapp"
    }
  ],
  "publisher": "University of Delaware",
  "genre": "Master's thesis",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.58088/1svd-2v91",
  "DOI": "10.58088/1svd-2v91"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.58088/1svd-2v91`, OpenAlex `W3000697708`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `95db76620d75e5c0bb0176086467c6dbbb8d467700decff510770bbf8cc170f1`) are staged outside version control under gitignored `literature/downloads/metadata/chapp-2017-study-impact-non.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
