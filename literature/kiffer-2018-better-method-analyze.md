---
title: "A Better Method to Analyze Blockchain Consistency"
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
reference_key: "kiffer-2018-better-method-analyze"
---
# A Better Method to Analyze Blockchain Consistency

This record registers and evaluates *A Better Method to Analyze Blockchain Consistency* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kiffer, L., Rajaraman, R., & Shelat, A. A. (2018). *A Better Method to Analyze Blockchain Consistency*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3243734.3243814).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kiffer-2018-better-method-analyze",
  "type": "paper-conference",
  "title": "A Better Method to Analyze Blockchain Consistency",
  "author": [
    {
      "given": "Lucianna",
      "family": "Kiffer"
    },
    {
      "given": "Rajmohan",
      "family": "Rajaraman"
    },
    {
      "given": "Abhi A.",
      "family": "Shelat"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1145/3243734.3243814",
  "DOI": "10.1145/3243734.3243814"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3243734.3243814`, OpenAlex `W2890364458`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `167` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `632f2ab42ea3f10561da266e4241a6c9e608499f72cfd73e5e8ca70e45cd7873`) are staged outside version control under gitignored `literature/downloads/metadata/kiffer-2018-better-method-analyze.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Kiffer-Rajaraman-shelat CCS'18 Markov-chain consistency framework under network delay. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
