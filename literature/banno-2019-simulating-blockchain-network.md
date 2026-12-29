---
title: "Simulating a Blockchain Network with SimBlock"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "banno-2019-simulating-blockchain-network"
---
# Simulating a Blockchain Network with SimBlock

This record registers and evaluates *Simulating a Blockchain Network with SimBlock* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Banno, R., & Shudo, K. (2019). *Simulating a Blockchain Network with SimBlock*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/bloc.2019.8751431).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "banno-2019-simulating-blockchain-network",
  "type": "paper-conference",
  "title": "Simulating a Blockchain Network with SimBlock",
  "author": [
    {
      "given": "Ryohei",
      "family": "Banno"
    },
    {
      "given": "Kazuyuki",
      "family": "Shudo"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1109/bloc.2019.8751431",
  "DOI": "10.1109/bloc.2019.8751431"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/bloc.2019.8751431`, OpenAlex `W2954913237`). Inspected abstract and bibliographic scope (828 characters of registry abstract text; `52` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d6655633cef1484da874d3a5c6b58675c88d9be74bc933ca903858d77bb25e3e`) are staged outside version control under gitignored `literature/downloads/metadata/banno-2019-simulating-blockchain-network.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P10`** (*Reproducible Simulation Engineering, Counter-Based PRNGs, and Evidentiary Quality*), supporting **Deterministic Rust Execution Core, ChaCha20 Stream Partitioning, and Corpus Governance** across **M0, M1, M2 (Gates M2.1 & M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Ensures platform-independent deterministic floating-point reductions, collision-free cryptographic (path, stage, step) counter-based random-stream partitioning, numerical stability in log-space summations, and rigorous citation-pathology / replication screening. Specific anchor note: Aoki et al. (2019) SimBlock event-driven blockchain network simulator comparator. Pillar methodological boundary: Bitwise deterministic replay proves implementation reproducibility conditional on a specified model and dataset digest, not external validity of structural economic assumptions.
