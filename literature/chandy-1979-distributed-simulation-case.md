---
title: "Distributed Simulation: A Case Study in Design and Verification of Distributed Programs"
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
reference_key: "chandy-1979-distributed-simulation-case"
---
# Distributed Simulation: A Case Study in Design and Verification of Distributed Programs

This record registers and evaluates *Distributed Simulation: A Case Study in Design and Verification of Distributed Programs* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chandy, K. M., & Misra, J. (1979). *Distributed Simulation: A Case Study in Design and Verification of Distributed Programs*. IEEE Transactions on Software Engineering. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tse.1979.230182).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chandy-1979-distributed-simulation-case",
  "type": "article-journal",
  "title": "Distributed Simulation: A Case Study in Design and Verification of Distributed Programs",
  "author": [
    {
      "given": "K. Mani",
      "family": "Chandy"
    },
    {
      "given": "Jayadev",
      "family": "Misra"
    }
  ],
  "container-title": "IEEE Transactions on Software Engineering",
  "issued": {
    "date-parts": [
      [
        1979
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
  "URL": "https://doi.org/10.1109/tse.1979.230182",
  "DOI": "10.1109/tse.1979.230182"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tse.1979.230182`, OpenAlex `W2089867526`). Inspected abstract and bibliographic scope (806 characters of registry abstract text; `1220` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e6003773dcb65bba8cb5e9283b275c8db650dfef1441470188e57b1f278e2453`) are staged outside version control under gitignored `literature/downloads/metadata/chandy-1979-distributed-simulation-case.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Chandy & Misra (1979) distributed causal discrete-event simulation ordering invariant. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
