---
title: "Simulation of nonhomogeneous poisson processes by thinning"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lewis-1979-simulation-nonhomogeneous-poisson"
---
# Simulation of nonhomogeneous poisson processes by thinning

This record registers and evaluates *Simulation of nonhomogeneous poisson processes by thinning* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lewis, P., & Shedler, G. S. (1979). *Simulation of nonhomogeneous poisson processes by thinning*. Naval Research Logistics Quarterly. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1002/nav.3800260304).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lewis-1979-simulation-nonhomogeneous-poisson",
  "type": "article-journal",
  "title": "Simulation of nonhomogeneous poisson processes by thinning",
  "author": [
    {
      "given": "Peter",
      "family": "Lewis"
    },
    {
      "given": "Gerald S.",
      "family": "Shedler"
    }
  ],
  "container-title": "Naval Research Logistics Quarterly",
  "issued": {
    "date-parts": [
      [
        1979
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
  "URL": "https://doi.org/10.1002/nav.3800260304",
  "DOI": "10.1002/nav.3800260304"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1002/nav.3800260304`, OpenAlex `W2052923946`). Inspected abstract and bibliographic scope (478 characters of registry abstract text; `1118` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `12b0c41f5afbb346f0c6b26a3a6140756e990691b4cd9d90c2e1d4125d7ad207`) are staged outside version control under gitignored `literature/downloads/metadata/lewis-1979-simulation-nonhomogeneous-poisson.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Lewis & Shedler (1979) exact acceptance-rejection thinning algorithm for simulating nonhomogeneous Poisson arrival processes under time-varying hashrate or jump intensity. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
