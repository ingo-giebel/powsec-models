---
title: "Reproducible AI Requires Reproducible Randomness"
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
reference_key: "bertrand-2026-reproducible-requires"
---
# Reproducible AI Requires Reproducible Randomness

This record registers and evaluates *Reproducible AI Requires Reproducible Randomness* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bertrand, A., Schmitt, T., Nguifo, E. M., & Hill, D. R. (2026). *Reproducible AI Requires Reproducible Randomness*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2609.26461).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bertrand-2026-reproducible-requires",
  "type": "report",
  "title": "Reproducible AI Requires Reproducible Randomness",
  "author": [
    {
      "given": "Anthony",
      "family": "Bertrand"
    },
    {
      "given": "Tom",
      "family": "Schmitt"
    },
    {
      "given": "Engelbert Mephu",
      "family": "Nguifo"
    },
    {
      "given": "David R.C.",
      "family": "Hill"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2609.26461",
  "DOI": "10.48550/arxiv.2609.26461"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2609.26461`, arXiv `2609.26461`, OpenAlex `W7214115268`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1190244` bytes, SHA-256 `97ebd8d53f8d542e4931b82620a3db3286386439d877025795b909fe63f89ebc`) and full registry metadata snapshot (SHA-256 `9e85c04bbffe13f19d632b413034c439fc009776a07ee35552534e55bce5bdd7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `65/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
