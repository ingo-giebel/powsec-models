---
title: "A Systematic Review and Empirical Analysis of Blockchain Simulators"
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
reference_key: "paulavi-2021-systematic-review-empirical"
---
# A Systematic Review and Empirical Analysis of Blockchain Simulators

This record registers and evaluates *A Systematic Review and Empirical Analysis of Blockchain Simulators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Paulavičius, R., Grigaitis, S., & Filatovas, E. (2021). *A Systematic Review and Empirical Analysis of Blockchain Simulators*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2021.3063324).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "paulavi-2021-systematic-review-empirical",
  "type": "article-journal",
  "title": "A Systematic Review and Empirical Analysis of Blockchain Simulators",
  "author": [
    {
      "given": "Remigijus",
      "family": "Paulavi\u010dius"
    },
    {
      "given": "Saulius",
      "family": "Grigaitis"
    },
    {
      "given": "Ernestas",
      "family": "Filatovas"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2021.3063324",
  "DOI": "10.1109/access.2021.3063324"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2021.3063324`, OpenAlex `W3134254533`). Inspected abstract and bibliographic scope (1104 characters of registry abstract text; `73` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4234823` bytes, SHA-256 `ba81bfbf8289d7f870e1f1d990cc0d21b6d9e2afd9e26d0bdff70e8adb1653b2`) and full registry metadata snapshot (SHA-256 `ecca84bb302cc2697c12ad3aa5d4dfd30a927691166041f0772bfe4c7c32666f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Paulavicius et al. (2021) systematic survey of blockchain simulation tools and fidelity gaps. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
