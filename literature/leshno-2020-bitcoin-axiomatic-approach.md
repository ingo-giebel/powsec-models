---
title: "Bitcoin: An Axiomatic Approach and an Impossibility Theorem"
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
reference_key: "leshno-2020-bitcoin-axiomatic-approach"
---
# Bitcoin: An Axiomatic Approach and an Impossibility Theorem

This record registers and evaluates *Bitcoin: An Axiomatic Approach and an Impossibility Theorem* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Leshno, J. D., & Strack, P. (2020). *Bitcoin: An Axiomatic Approach and an Impossibility Theorem*. American Economic Review Insights. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1257/aeri.20190494).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "leshno-2020-bitcoin-axiomatic-approach",
  "type": "article-journal",
  "title": "Bitcoin: An Axiomatic Approach and an Impossibility Theorem",
  "author": [
    {
      "given": "Jacob D.",
      "family": "Leshno"
    },
    {
      "given": "Philipp",
      "family": "Strack"
    }
  ],
  "container-title": "American Economic Review Insights",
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
  "URL": "https://doi.org/10.1257/aeri.20190494",
  "DOI": "10.1257/aeri.20190494"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1257/aeri.20190494`, OpenAlex `W3081888046`). Inspected abstract and bibliographic scope (693 characters of registry abstract text; `96` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `58a407eaab5ba7e47a9628a49efe7531f1a64730728369fcbc7a9f308e2e5e41`) are staged outside version control under gitignored `literature/downloads/metadata/leshno-2020-bitcoin-axiomatic-approach.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Leshno & Strack AER:Insights impossibility characterization of anonymous PoW decentralization. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
