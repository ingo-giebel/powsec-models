---
title: "TestU01: A C library for empirical testing of random number generators"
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
reference_key: "l-2007-testu01-library-empirical"
---
# TestU01: A C library for empirical testing of random number generators

This record registers and evaluates *TestU01: A C library for empirical testing of random number generators* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

L’Ecuyer, P., & Simard, R. (2007). *TestU01: A C library for empirical testing of random number generators*. ACM Transactions on Mathematical Software. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/1268776.1268777).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "l-2007-testu01-library-empirical",
  "type": "article-journal",
  "title": "TestU01: A C library for empirical testing of random number generators",
  "author": [
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Richard",
      "family": "Simard"
    }
  ],
  "container-title": "ACM Transactions on Mathematical Software",
  "issued": {
    "date-parts": [
      [
        2007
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
  "URL": "https://doi.org/10.1145/1268776.1268777",
  "DOI": "10.1145/1268776.1268777"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/1268776.1268777`, OpenAlex `W1963898916`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1328` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cab5802fcf3b9b2ce8217ea99589fa255508e440696c6298059a8ed015006c89`) are staged outside version control under gitignored `literature/downloads/metadata/l-2007-testu01-library-empirical.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: L'Ecuyer & Simard (2007) TOMS TestU01 empirical statistical testing suite for uniform RNGs. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
