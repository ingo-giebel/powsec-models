---
title: "Shadow-Bitcoin: Scalable Simulation via Direct Execution of Multi-threaded Applications"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "miller-2015-shadow-bitcoin-scalable-simulation"
---
# Shadow-Bitcoin: Scalable Simulation via Direct Execution of Multi-threaded Applications

This record registers and evaluates *Shadow-Bitcoin: Scalable Simulation via Direct Execution of Multi-threaded Applications* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Miller, A., & Jansen, R. (2015). *Shadow-Bitcoin: Scalable Simulation via Direct Execution of Multi-threaded Applications*. 8th USENIX Workshop on Cyber Security Experimentation and Test (CSET 15). Retrieved December 7, 2026, from [primary source](https://www.usenix.org/conference/cset15/workshop-program/presentation/miller).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "miller-2015-shadow-bitcoin-scalable-simulation",
  "type": "paper-conference",
  "title": "Shadow-Bitcoin: Scalable Simulation via Direct Execution of Multi-threaded Applications",
  "author": [
    {
      "given": "Andrew",
      "family": "Miller"
    },
    {
      "given": "Rob",
      "family": "Jansen"
    }
  ],
  "container-title": "8th USENIX Workshop on Cyber Security Experimentation and Test (CSET 15)",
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
  "URL": "https://www.usenix.org/conference/cset15/workshop-program/presentation/miller"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2207823432`; indexed venue `USENIX CSET`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by OpenAlex; `72` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `3399853` bytes, SHA-256 `6970876913290fe65e1cb72196ba71a6bbc752b32d7cda320b1beec948ea7612`) and full registry metadata snapshot (SHA-256 `488ccebf288351b0300172aaca11b53c6232ce2aeebe394912ed257695323d1d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `20/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Direct-execution discrete-event Bitcoin network simulator baseline illustrating why full P2P binary emulation cannot scale to 10,000+ multi-month economic Monte Carlo trajectories. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
