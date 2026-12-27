---
title: "Calendar queues: a fast 0(1) priority queue implementation for the simulation event set problem"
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
reference_key: "brown-1988-calendar-queues-fast"
---
# Calendar queues: a fast 0(1) priority queue implementation for the simulation event set problem

This record registers and evaluates *Calendar queues: a fast 0(1) priority queue implementation for the simulation event set problem* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Brown, R. (1988). *Calendar queues: a fast 0(1) priority queue implementation for the simulation event set problem*. Communications of the ACM. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/63039.63045).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "brown-1988-calendar-queues-fast",
  "type": "article-journal",
  "title": "Calendar queues: a fast 0(1) priority queue implementation for the simulation event set problem",
  "author": [
    {
      "given": "Randy",
      "family": "Brown"
    }
  ],
  "container-title": "Communications of the ACM",
  "issued": {
    "date-parts": [
      [
        1988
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
  "URL": "https://doi.org/10.1145/63039.63045",
  "DOI": "10.1145/63039.63045"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/63039.63045`, OpenAlex `W2115264714`). Inspected abstract and bibliographic scope (511 characters of registry abstract text; `422` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ee1d07a22f22714d5af30ec1af72e5acc399d00c1872f7532e70dfb5fc199aa8`) are staged outside version control under gitignored `literature/downloads/metadata/brown-1988-calendar-queues-fast.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Brown (1988) CACM Calendar Queues O(1) priority-queue scheduling for discrete-event simulators. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
