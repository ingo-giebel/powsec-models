---
title: "What every computer scientist should know about floating-point arithmetic"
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
reference_key: "goldberg-1991-what-every-computer"
---
# What every computer scientist should know about floating-point arithmetic

This record registers and evaluates *What every computer scientist should know about floating-point arithmetic* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Goldberg, D. T. (1991). *What every computer scientist should know about floating-point arithmetic*. ACM Computing Surveys. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/103162.103163).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "goldberg-1991-what-every-computer",
  "type": "article-journal",
  "title": "What every computer scientist should know about floating-point arithmetic",
  "author": [
    {
      "given": "David Theo",
      "family": "Goldberg"
    }
  ],
  "container-title": "ACM Computing Surveys",
  "issued": {
    "date-parts": [
      [
        1991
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
  "URL": "https://doi.org/10.1145/103162.103163",
  "DOI": "10.1145/103162.103163"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/103162.103163`, OpenAlex `W2169004268`). Inspected abstract and bibliographic scope (835 characters of registry abstract text; `2505` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `cd57ecccac29e846b7923e328e06fb85148fa854013e9e44919259b773e9b20e`) are staged outside version control under gitignored `literature/downloads/metadata/goldberg-1991-what-every-computer.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Goldberg (1991) ACM Computing Surveys floating-point non-associativity and rounding error analysis. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
