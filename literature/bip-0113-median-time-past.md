---
title: "BIP 113: Median Time-Past as Endpoint for Lock-Time Calculations"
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
reference_key: "bip-0113-median-time-past"
---
# BIP 113: Median Time-Past as Endpoint for Lock-Time Calculations

This record registers and evaluates *BIP 113: Median Time-Past as Endpoint for Lock-Time Calculations* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kerin, T., & Friedenbach, M. (2015). *BIP 113: Median Time-Past as Endpoint for Lock-Time Calculations*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0113.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0113-median-time-past",
  "type": "standard",
  "title": "BIP 113: Median Time-Past as Endpoint for Lock-Time Calculations",
  "author": [
    {
      "given": "Thomas",
      "family": "Kerin"
    },
    {
      "given": "Mark",
      "family": "Friedenbach"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0113.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0113.mediawiki`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `4656` bytes, SHA-256 `f0643ba529837a673015a37287c21972bfa24cebfdc67e2844c6ad8d51d1ea69`) and full registry metadata snapshot (SHA-256 `0bd93ca80cfaf143f14443f507fdb562d8a762a9775363fc06a23252bafea0df`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Defines the 11-block Median-Time-Past monotonicity rule constraining timestamp skew and timewarp boundary attacks. Source-specific methodological boundary: Normative consensus specification evaluating lock-time and deployment thresholds against the 11-block Median-Time-Past (MTP) lag while leaving pow.cpp difficulty-adjustment timespans on raw boundary header nTime.
