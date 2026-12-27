---
title: "A Statistical and Entropy-Based Analysis of Randomness in Pseudorandom Number Generators (PRNGs): Are They Truly Random?"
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
reference_key: "khemka-2025-statistical-entropy-analysis"
---
# A Statistical and Entropy-Based Analysis of Randomness in Pseudorandom Number Generators (PRNGs): Are They Truly Random?

This record registers and evaluates *A Statistical and Entropy-Based Analysis of Randomness in Pseudorandom Number Generators (PRNGs): Are They Truly Random?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Khemka, S. D. (2025). *A Statistical and Entropy-Based Analysis of Randomness in Pseudorandom Number Generators (PRNGs): Are They Truly Random?*. IOSR Journal of Computer Engineering. Retrieved December 7, 2026, from [primary source](https://doi.org/10.9790/0661-2703037791).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "khemka-2025-statistical-entropy-analysis",
  "type": "article-journal",
  "title": "A Statistical and Entropy-Based Analysis of Randomness in Pseudorandom Number Generators (PRNGs): Are They Truly Random?",
  "author": [
    {
      "given": "Shaurya Deepak",
      "family": "Khemka"
    }
  ],
  "container-title": "IOSR Journal of Computer Engineering",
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
  "URL": "https://doi.org/10.9790/0661-2703037791",
  "DOI": "10.9790/0661-2703037791"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.9790/0661-2703037791`, OpenAlex `W4415915310`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `94cf7d57fcb2a583516bc22876fd0953829197055596da456f3b1415d9622d8c`) are staged outside version control under gitignored `literature/downloads/metadata/khemka-2025-statistical-entropy-analysis.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `69/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
