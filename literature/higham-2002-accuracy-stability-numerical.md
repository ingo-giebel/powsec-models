---
title: "Accuracy and Stability of Numerical Algorithms: Second Edition"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "higham-2002-accuracy-stability-numerical"
---
# Accuracy and Stability of Numerical Algorithms: Second Edition

This record registers and evaluates *Accuracy and Stability of Numerical Algorithms: Second Edition* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Higham, N. J. (2002). *Accuracy and Stability of Numerical Algorithms: Second Edition*. Society for Industrial and Applied Mathematics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1137/1.9780898718027).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "higham-2002-accuracy-stability-numerical",
  "type": "book",
  "title": "Accuracy and Stability of Numerical Algorithms: Second Edition",
  "author": [
    {
      "given": "Nicholas J.",
      "family": "Higham"
    }
  ],
  "publisher": "Society for Industrial and Applied Mathematics",
  "issued": {
    "date-parts": [
      [
        2002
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
  "URL": "https://doi.org/10.1137/1.9780898718027",
  "DOI": "10.1137/1.9780898718027"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1137/1.9780898718027`, OpenAlex `W2020804487`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `4157` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9ad4c935cf409ada3c4db94ea2e18a1e61ce1edcff192b19f4d4a3f005923ce0`) are staged outside version control under gitignored `literature/downloads/metadata/higham-2002-accuracy-stability-numerical.json`; only a frontmatter preview was publicly accessible, so full monograph PDF download remained publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Higham (2002) SIAM numerical stability analysis of floating-point summation and log-space arithmetic. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
