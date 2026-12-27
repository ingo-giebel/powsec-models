---
title: "Simulation Modeling and Analysis"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "law-2015-simulation-modeling-analysis"
---
# Simulation Modeling and Analysis

This record registers and evaluates *Simulation Modeling and Analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Law, A. M. (2015). *Simulation Modeling and Analysis*. McGraw-Hill Education (5th Edition). Retrieved December 7, 2026, from [primary source](https://openalex.org/W2073394185).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "law-2015-simulation-modeling-analysis",
  "type": "book",
  "title": "Simulation Modeling and Analysis",
  "author": [
    {
      "given": "Averill M.",
      "family": "Law"
    }
  ],
  "container-title": "McGraw-Hill Education (5th Edition)",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://openalex.org/W2073394185"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2073394185`). Inspected bibliographic registry record and project screening scope (no verbatim registry abstract returned by OpenAlex; textbook monograph, `n/a` scholarly citation-index count because OpenAlex `W2073394185` indexes a book review rather than the monograph, authority scored by canonical-textbook status). Authoritative bibliographic metadata provenance (SHA-256 `fd582bf29f9a66ecbd71c5d607bd7d023fbf6b55489107e5fed842d559dc5794`) is staged outside version control under gitignored `literature/downloads/metadata/law-2015-simulation-modeling-analysis.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `14/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Canonical discrete-event simulation reference governing next-event time progression, common-random-numbers synchronization across counterfactual policy runs, and output confidence-interval verification. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
