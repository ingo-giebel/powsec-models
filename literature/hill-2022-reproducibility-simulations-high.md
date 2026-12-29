---
title: "Reproducibility of simulations and High Performance Computing"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "hill-2022-reproducibility-simulations-high"
---
# Reproducibility of simulations and High Performance Computing

This record registers and evaluates *Reproducibility of simulations and High Performance Computing* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hill, D. R. C. (2022). *Reproducibility of simulations and High Performance Computing*. In *ESM 2022, European Simulation and Modeling Conference* (pp. 5–9). EUROSIS-ETI. Archived on HAL (`hal-04045230`). Retrieved December 7, 2026, from [primary source](https://hal.uca.fr/hal-04045230).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hill-2022-reproducibility-simulations-high",
  "type": "paper-conference",
  "title": "Reproducibility of simulations and High Performance Computing",
  "author": [
    {
      "given": "David R.C.",
      "family": "Hill"
    }
  ],
  "container-title": "ESM 2022, European Simulation and Modelling Conference",
  "publisher": "EUROSIS-ETI",
  "page": "5-9",
  "archive": "HAL",
  "archive_location": "hal-04045230",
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
  "URL": "https://hal.uca.fr/hal-04045230"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W4360988997`) and reconciled on `2026-12-29` against the HAL archival record (`hal-04045230`, document type `COMM`, `ESM 2022, European Simulation and Modelling Conference`, Porto, October 2022, pp. `5-9`, published by `EUROSIS-ETI`, with `HAL` recorded solely as open archive). Inspected abstract and bibliographic scope (906 characters of registry abstract text; `12` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4d5d3cd202579c0dca6f8de0e7cb7509754a2ba7c58925e0d58be2f300de923a`) are staged outside version control under gitignored `literature/downloads/metadata/hill-2022-reproducibility-simulations-high.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
