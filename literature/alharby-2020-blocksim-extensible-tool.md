---
title: "BlockSim: An Extensible Simulation Tool for Blockchain Systems"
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
reference_key: "alharby-2020-blocksim-extensible-tool"
---
# BlockSim: An Extensible Simulation Tool for Blockchain Systems

This record registers and evaluates *BlockSim: An Extensible Simulation Tool for Blockchain Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Alharby, M., & van Moorsel, A. (2020). *BlockSim: An Extensible Simulation Tool for Blockchain Systems*. Frontiers in Blockchain. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3389/fbloc.2020.00028).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "alharby-2020-blocksim-extensible-tool",
  "type": "article-journal",
  "title": "BlockSim: An Extensible Simulation Tool for Blockchain Systems",
  "author": [
    {
      "given": "Maher",
      "family": "Alharby"
    },
    {
      "given": "Aad",
      "family": "van Moorsel"
    }
  ],
  "container-title": "Frontiers in Blockchain",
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
  "URL": "https://doi.org/10.3389/fbloc.2020.00028",
  "DOI": "10.3389/fbloc.2020.00028"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3389/fbloc.2020.00028`, arXiv `2004.13438`, OpenAlex `W3023088469`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `125` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1317423` bytes, SHA-256 `9f904905b3acf2a72b366eb0e003dd7d0a245f2411aa878cb5c578e0457e17b2`) and full registry metadata snapshot (SHA-256 `d0696a95081c404ea3a736d1481be6c6a2e1f0d4200de1b79f5444b3695b3583`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Alharby & van Moorsel (2020) BlockSim discrete-event blockchain incentive simulator comparator. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
