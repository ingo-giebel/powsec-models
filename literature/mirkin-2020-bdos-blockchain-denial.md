---
title: "BDoS: Blockchain Denial-of-Service"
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
reference_key: "mirkin-2020-bdos-blockchain-denial"
---
# BDoS: Blockchain Denial-of-Service

This record registers and evaluates *BDoS: Blockchain Denial-of-Service* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mirkin, M., Ji, Y., Pang, J., Klages‐Mundt, A., Eyal, I., & Juels, A. (2020). *BDoS: Blockchain Denial-of-Service*. ACM SIGSAC Conference on Computer and Communications Security (CCS). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3372297.3417247).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mirkin-2020-bdos-blockchain-denial",
  "type": "paper-conference",
  "title": "BDoS: Blockchain Denial-of-Service",
  "author": [
    {
      "given": "Michael",
      "family": "Mirkin"
    },
    {
      "given": "Yan",
      "family": "Ji"
    },
    {
      "given": "Jonathan",
      "family": "Pang"
    },
    {
      "given": "Ariah",
      "family": "Klages\u2010Mundt"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "ACM SIGSAC Conference on Computer and Communications Security (CCS)",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1145/3372297.3417247",
  "DOI": "10.1145/3372297.3417247"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3372297.3417247`, arXiv `1912.07497`, OpenAlex `W2995930544`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `157` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1094896` bytes, SHA-256 `4c918ca3a05e3301526518eb6ab45a15e04643ce1ac57c98ff9aaa4d94f6a341`) and full registry metadata snapshot (SHA-256 `6e46581296d93879ba6f49844ba3af8631a16d36e463a186da33d3dbde10a764`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `20/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
