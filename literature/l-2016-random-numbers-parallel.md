---
title: "Random numbers for parallel computers: Requirements and methods, with emphasis on GPUs"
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
reference_key: "l-2016-random-numbers-parallel"
---
# Random numbers for parallel computers: Requirements and methods, with emphasis on GPUs

This record registers and evaluates *Random numbers for parallel computers: Requirements and methods, with emphasis on GPUs* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P., Munger, D., Oreshkin, B. N., & Simard, R. (2016). *Random numbers for parallel computers: Requirements and methods, with emphasis on GPUs*. Mathematics and Computers in Simulation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.matcom.2016.05.005).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2016-random-numbers-parallel",
  "type": "article-journal",
  "title": "Random numbers for parallel computers: Requirements and methods, with emphasis on GPUs",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "David",
      "family": "Munger"
    },
    {
      "given": "Boris N.",
      "family": "Oreshkin"
    },
    {
      "given": "Richard",
      "family": "Simard"
    }
  ],
  "container-title": "Mathematics and Computers in Simulation",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1016/j.matcom.2016.05.005",
  "DOI": "10.1016/j.matcom.2016.05.005"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.matcom.2016.05.005`, OpenAlex `W2416145065`). Inspected abstract and bibliographic scope (503 characters of registry abstract text; `65` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6e16f8e8c6501beca4efa7f7c70b0e1c1d7233b9cef860e8188d4a0850c96941`) are staged outside version control under gitignored `literature/downloads/metadata/l-2016-random-numbers-parallel.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: L'Ecuyer et al. (2017) random numbers for parallel computers: requirements and stream partitioning. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
