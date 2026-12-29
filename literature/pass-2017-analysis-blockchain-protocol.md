---
title: "Analysis of the Blockchain Protocol in Asynchronous Networks"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "pass-2017-analysis-blockchain-protocol"
---
# Analysis of the Blockchain Protocol in Asynchronous Networks

This record registers and evaluates *Analysis of the Blockchain Protocol in Asynchronous Networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Pass, R., Seeman, L., & Shelat, A. A. (2017). *Analysis of the Blockchain Protocol in Asynchronous Networks*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-319-56614-6_22).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "pass-2017-analysis-blockchain-protocol",
  "type": "paper-conference",
  "title": "Analysis of the Blockchain Protocol in Asynchronous Networks",
  "author": [
    {
      "given": "Rafael",
      "family": "Pass"
    },
    {
      "given": "Lior",
      "family": "Seeman"
    },
    {
      "given": "Abhi A.",
      "family": "Shelat"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1007/978-3-319-56614-6_22",
  "DOI": "10.1007/978-3-319-56614-6_22"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-319-56614-6_22`, OpenAlex `W2613387059`). Inspected registry bibliographic record, venue classification, and citation metadata (`743` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `6fd7988949097efe2f015ffb7db95e5b219847fac3f0999648795117738a8300`) are staged outside version control under gitignored `literature/downloads/metadata/pass-2017-analysis-blockchain-protocol.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Pass, Seeman, & Shelat (EUROCRYPT 2017) formal consistency and liveness bounds for Nakamoto PoW consensus under bounded asynchronous network propagation delays. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
