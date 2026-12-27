---
title: "Virtual time"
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
reference_key: "jefferson-1985-virtual-time"
---
# Virtual time

This record registers and evaluates *Virtual time* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jefferson, D. R. (1985). *Virtual time*. ACM Transactions on Programming Languages and Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3916.3988).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jefferson-1985-virtual-time",
  "type": "article-journal",
  "title": "Virtual time",
  "author": [
    {
      "given": "David R.",
      "family": "Jefferson"
    }
  ],
  "container-title": "ACM Transactions on Programming Languages and Systems",
  "issued": {
    "date-parts": [
      [
        1985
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
  "URL": "https://doi.org/10.1145/3916.3988",
  "DOI": "10.1145/3916.3988"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3916.3988`, OpenAlex `W2296636214`). Inspected abstract and bibliographic scope (532 characters of registry abstract text; `2598` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0c6192394d69332ee1b79b8a17e8b869311745dc92a752fa3b8124ad3c1c617b`) are staged outside version control under gitignored `literature/downloads/metadata/jefferson-1985-virtual-time.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Jefferson (1985) TOPLAS Virtual Time causal event synchronization foundation. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
