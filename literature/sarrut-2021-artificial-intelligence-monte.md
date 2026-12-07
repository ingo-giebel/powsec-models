---
title: "Artificial Intelligence for Monte Carlo Simulation in Medical Physics"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sarrut-2021-artificial-intelligence-monte"
---
# Artificial Intelligence for Monte Carlo Simulation in Medical Physics

This record registers and evaluates *Artificial Intelligence for Monte Carlo Simulation in Medical Physics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sarrut, D., Etxebeste, A., Muñoz, E., Krah, N., & Létang, J. M. (2021). *Artificial Intelligence for Monte Carlo Simulation in Medical Physics*. Frontiers in Physics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fphy.2021.738112).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sarrut-2021-artificial-intelligence-monte",
  "type": "article-journal",
  "title": "Artificial Intelligence for Monte Carlo Simulation in Medical Physics",
  "author": [
    {
      "given": "David",
      "family": "Sarrut"
    },
    {
      "given": "Ane",
      "family": "Etxebeste"
    },
    {
      "given": "Enrique",
      "family": "Mu\u00f1oz"
    },
    {
      "given": "Nils",
      "family": "Krah"
    },
    {
      "given": "Jean Michel",
      "family": "L\u00e9tang"
    }
  ],
  "container-title": "Frontiers in Physics",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.3389/fphy.2021.738112",
  "DOI": "10.3389/fphy.2021.738112"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fphy.2021.738112`, OpenAlex `W3209109001`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `70` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `3b2497a47e7aac8e743c93e1cc8be577df902690653724e46cdc3ef13492f6dc`) are staged outside version control under gitignored `literature/downloads/metadata/sarrut-2021-artificial-intelligence-monte.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
