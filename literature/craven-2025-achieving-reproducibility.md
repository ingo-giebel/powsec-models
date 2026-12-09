---
title: "Achieving Reproducibility and Replicability of Molecular Dynamics and Monte Carlo Simulations Using the Molecular Simulation Design Framework (MoSDeF)"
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
reference_key: "craven-2025-achieving-reproducibility"
---
# Achieving Reproducibility and Replicability of Molecular Dynamics and Monte Carlo Simulations Using the Molecular Simulation Design Framework (MoSDeF)

This record registers and evaluates *Achieving Reproducibility and Replicability of Molecular Dynamics and Monte Carlo Simulations Using the Molecular Simulation Design Framework (MoSDeF)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Craven, N. C., Singh, R., Quach, C. D., Gilmer, J., Crawford, B., Marin‐Rimoldi, E., ... Smith, R. W. (2025). *Achieving Reproducibility and Replicability of Molecular Dynamics and Monte Carlo Simulations Using the Molecular Simulation Design Framework (MoSDeF)*. Journal of Chemical & Engineering Data. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1021/acs.jced.5c00010).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "craven-2025-achieving-reproducibility",
  "type": "article-journal",
  "title": "Achieving Reproducibility and Replicability of Molecular Dynamics and Monte Carlo Simulations Using the Molecular Simulation Design Framework (MoSDeF)",
  "author": [
    {
      "given": "Nicholas C.",
      "family": "Craven"
    },
    {
      "given": "Ramanish",
      "family": "Singh"
    },
    {
      "given": "Co D.",
      "family": "Quach"
    },
    {
      "given": "Justin",
      "family": "Gilmer"
    },
    {
      "given": "Brad",
      "family": "Crawford"
    },
    {
      "given": "Eliseo",
      "family": "Marin\u2010Rimoldi"
    },
    {
      "given": "Ryan W.",
      "family": "Smith"
    },
    {
      "given": "Ryan S.",
      "family": "DeFever"
    },
    {
      "given": "Maxim S.",
      "family": "Dyukov"
    },
    {
      "given": "Jenny W.",
      "family": "Fothergill"
    }
  ],
  "container-title": "Journal of Chemical & Engineering Data",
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
  "URL": "https://doi.org/10.1021/acs.jced.5c00010",
  "DOI": "10.1021/acs.jced.5c00010"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1021/acs.jced.5c00010`, OpenAlex `W4410764935`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `22` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `8e632fe3b2918776fffaac0a22845c115e2fd6858d037e09d1d9b3e3ebd7cc5a`) are staged outside version control under gitignored `literature/downloads/metadata/craven-2025-achieving-reproducibility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
