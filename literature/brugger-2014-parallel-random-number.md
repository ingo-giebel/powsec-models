---
title: "On parallel random number generation for accelerating simulations of communication systems"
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
reference_key: "brugger-2014-parallel-random-number"
---
# On parallel random number generation for accelerating simulations of communication systems

This record registers and evaluates *On parallel random number generation for accelerating simulations of communication systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brugger, C., Weithoffer, S., De Schryver, C., Wasenmüller, U., & Wehn, N. (2014). *On parallel random number generation for accelerating simulations of communication systems*. Advances in radio science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5194/ars-12-75-2014).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brugger-2014-parallel-random-number",
  "type": "article-journal",
  "title": "On parallel random number generation for accelerating simulations of communication systems",
  "author": [
    {
      "given": "Christian",
      "family": "Brugger"
    },
    {
      "given": "Stefan",
      "family": "Weithoffer"
    },
    {
      "given": "Christian",
      "family": "De Schryver"
    },
    {
      "given": "Uwe",
      "family": "Wasenm\u00fcller"
    },
    {
      "given": "Norbert",
      "family": "Wehn"
    }
  ],
  "container-title": "Advances in radio science",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.5194/ars-12-75-2014",
  "DOI": "10.5194/ars-12-75-2014"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5194/ars-12-75-2014`, OpenAlex `W2152642884`). Inspected abstract and bibliographic scope (1119 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `141504` bytes, SHA-256 `5d2d6a6edf5259f58ba4f3fa1c22dfdb92a3a8bebbca23b5a2c90932ad062abb`) and full registry metadata snapshot (SHA-256 `7b55c99ab4c880a884a3d7128933f4834cecfd4e91fd18ed970fb94e88c6ec5e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
