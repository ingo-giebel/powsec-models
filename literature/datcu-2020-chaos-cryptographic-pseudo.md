---
title: "Chaos Based Cryptographic Pseudo-Random Number Generator Template with Dynamic State Change"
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
reference_key: "datcu-2020-chaos-cryptographic-pseudo"
---
# Chaos Based Cryptographic Pseudo-Random Number Generator Template with Dynamic State Change

This record registers and evaluates *Chaos Based Cryptographic Pseudo-Random Number Generator Template with Dynamic State Change* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Datcu, O., Macovei, C., & Hobincu, R. (2020). *Chaos Based Cryptographic Pseudo-Random Number Generator Template with Dynamic State Change*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app10020451).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "datcu-2020-chaos-cryptographic-pseudo",
  "type": "article-journal",
  "title": "Chaos Based Cryptographic Pseudo-Random Number Generator Template with Dynamic State Change",
  "author": [
    {
      "given": "Octaviana",
      "family": "Datcu"
    },
    {
      "given": "Corina",
      "family": "Macovei"
    },
    {
      "given": "R.",
      "family": "Hobincu"
    }
  ],
  "container-title": "Applied Sciences",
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
  "URL": "https://doi.org/10.3390/app10020451",
  "DOI": "10.3390/app10020451"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app10020451`, OpenAlex `W3000666596`). Inspected abstract and bibliographic scope (1109 characters of registry abstract text; `50` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4bb22e317f3d451cf5361f4077db23374cb5e53a19403ba5efb6a54654809531`) are staged outside version control under gitignored `literature/downloads/metadata/datcu-2020-chaos-cryptographic-pseudo.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
