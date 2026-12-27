---
title: "Ten Simple Rules for Reproducible Computational Research"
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
reference_key: "sandve-2013-ten-simple-rules"
---
# Ten Simple Rules for Reproducible Computational Research

This record registers and evaluates *Ten Simple Rules for Reproducible Computational Research* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sandve, G. K., Nekrutenko, A., Taylor, J., & Hovig, E. J. (2013). *Ten Simple Rules for Reproducible Computational Research*. PLoS Computational Biology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1371/journal.pcbi.1003285).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sandve-2013-ten-simple-rules",
  "type": "article-journal",
  "title": "Ten Simple Rules for Reproducible Computational Research",
  "author": [
    {
      "given": "Geir Kjetil",
      "family": "Sandve"
    },
    {
      "given": "Anton",
      "family": "Nekrutenko"
    },
    {
      "given": "James",
      "family": "Taylor"
    },
    {
      "given": "Eivind J.",
      "family": "Hovig"
    }
  ],
  "container-title": "PLoS Computational Biology",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1371/journal.pcbi.1003285",
  "DOI": "10.1371/journal.pcbi.1003285"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1371/journal.pcbi.1003285`, OpenAlex `W2036318837`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1295` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `131527` bytes, SHA-256 `35648a3880bdd8bf30e8212a3847b7bd35f504ee5ccbd1ad3856d206acd181db`) and full registry metadata snapshot (SHA-256 `b3d5844b3c381cd2123b1e64a7e62ab16762d253f4d7660db24ec020dcf60d2c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Sandve et al. (2013) ten normative rules for reproducible computational scientific research. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
