---
title: "The role of measurement practices in the replicability of empirical findings"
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
reference_key: "b-2026-role-measurement-practices"
---
# The role of measurement practices in the replicability of empirical findings

This record registers and evaluates *The role of measurement practices in the replicability of empirical findings* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Böhm, C. M. (2026). *The role of measurement practices in the replicability of empirical findings* [Doctoral dissertation, RPTU Kaiserslautern-Landau]. Retrieved December 7, 2026, from [primary source](https://doi.org/10.26204/kluedo/13582).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "b-2026-role-measurement-practices",
  "type": "thesis",
  "title": "The role of measurement practices in the replicability of empirical findings",
  "author": [
    {
      "given": "Caroline M.",
      "family": "B\u00f6hm"
    }
  ],
  "publisher": "RPTU Kaiserslautern-Landau",
  "genre": "Doctoral dissertation",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.26204/kluedo/13582",
  "DOI": "10.26204/kluedo/13582"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.26204/kluedo/13582`, OpenAlex `W7212054642`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3450076` bytes, SHA-256 `8226baac590eedaa402b4fd5af4d3c268ceb60ea261af37ff61d57bd8b65b31a`) and full registry metadata snapshot (SHA-256 `adfd4e38a8f2e07396448ddb50758859f9d023f15f9daf7f2c78e3e95cd915fc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `67/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
