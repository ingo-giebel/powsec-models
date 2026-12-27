---
title: "Real-Time Block Rate Targeting"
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
reference_key: "harding-2020-real-time-block"
---
# Real-Time Block Rate Targeting

This record registers and evaluates *Real-Time Block Rate Targeting* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Harding, T. M. (2020). *Real-Time Block Rate Targeting*. Ledger. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5195/ledger.2020.195).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "harding-2020-real-time-block",
  "type": "article-journal",
  "title": "Real-Time Block Rate Targeting",
  "author": [
    {
      "given": "Thomas M",
      "family": "Harding"
    }
  ],
  "container-title": "Ledger",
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
  "URL": "https://doi.org/10.5195/ledger.2020.195",
  "DOI": "10.5195/ledger.2020.195"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5195/ledger.2020.195`, OpenAlex `W3015306390`). Inspected abstract and bibliographic scope (908 characters of registry abstract text; `5` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `13b3106dac5501582f69c7e526f763fe446691bfdb06e50192341a7ed9cc0878`) are staged outside version control under gitignored `literature/downloads/metadata/harding-2020-real-time-block.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `24/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
