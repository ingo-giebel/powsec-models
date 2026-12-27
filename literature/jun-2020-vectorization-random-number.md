---
title: "Vectorization of random number generation and reproducibility of concurrent particle transport simulation"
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
reference_key: "jun-2020-vectorization-random-number"
---
# Vectorization of random number generation and reproducibility of concurrent particle transport simulation

This record registers and evaluates *Vectorization of random number generation and reproducibility of concurrent particle transport simulation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jun, S. Y., Canal, P., Apostolakis, J., Gheata, A. G., & Moneta, L. (2020). *Vectorization of random number generation and reproducibility of concurrent particle transport simulation*. Journal of Physics Conference Series. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1088/1742-6596/1525/1/012054).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jun-2020-vectorization-random-number",
  "type": "article-journal",
  "title": "Vectorization of random number generation and reproducibility of concurrent particle transport simulation",
  "author": [
    {
      "given": "Soon Yung",
      "family": "Jun"
    },
    {
      "given": "Philippe",
      "family": "Canal"
    },
    {
      "given": "J.",
      "family": "Apostolakis"
    },
    {
      "given": "Andrei George",
      "family": "Gheata"
    },
    {
      "given": "L.",
      "family": "Moneta"
    }
  ],
  "container-title": "Journal of Physics Conference Series",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1088/1742-6596/1525/1/012054",
  "DOI": "10.1088/1742-6596/1525/1/012054"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1088/1742-6596/1525/1/012054`, OpenAlex `W3041098901`). Inspected abstract and bibliographic scope (1150 characters of registry abstract text; `4` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `a7e577994f9113fca30e3a27e34f45aa60a65bfce2af387c54662fab5eeab078`) are staged outside version control under gitignored `literature/downloads/metadata/jun-2020-vectorization-random-number.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `19/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
