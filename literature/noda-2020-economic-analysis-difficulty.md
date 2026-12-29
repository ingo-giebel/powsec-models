---
title: "An Economic Analysis of Difficulty Adjustment Algorithms in Proof-of-Work Blockchain Systems"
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
reference_key: "noda-2020-economic-analysis-difficulty"
---
# An Economic Analysis of Difficulty Adjustment Algorithms in Proof-of-Work Blockchain Systems

This record registers and evaluates *An Economic Analysis of Difficulty Adjustment Algorithms in Proof-of-Work Blockchain Systems* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Noda, S., Okumura, K., & Hashimoto, Y. (2020). *An Economic Analysis of Difficulty Adjustment Algorithms in Proof-of-Work Blockchain Systems*. ACM Conference on Economics and Computation (EC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3391403.3399475).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "noda-2020-economic-analysis-difficulty",
  "type": "paper-conference",
  "title": "An Economic Analysis of Difficulty Adjustment Algorithms in Proof-of-Work Blockchain Systems",
  "author": [
    {
      "given": "Shunya",
      "family": "Noda"
    },
    {
      "given": "Kyohei",
      "family": "Okumura"
    },
    {
      "given": "Yoshinori",
      "family": "Hashimoto"
    }
  ],
  "container-title": "ACM Conference on Economics and Computation (EC)",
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
  "URL": "https://doi.org/10.1145/3391403.3399475",
  "DOI": "10.1145/3391403.3399475"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3391403.3399475`, OpenAlex `W3125604357`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `30` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9822fffb1ee8bf39c6a3dedd4b8423cd85645559ad0bb01cfb98133fa54e69e9`) are staged outside version control under gitignored `literature/downloads/metadata/noda-2020-economic-analysis-difficulty.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Noda, Okumura, & Hashimoto (EC 2020, DOI 10.1145/3391403.3399475; archival journal expansion in International Economic Review 2025, DOI 10.1111/iere.70028; working draft SSRN 3410460): structural Lucas-critique analysis showing how endogenous miner entry/exit elasticity amplifies block-time variance under Bitcoin's discrete 2016-block Difficulty Adjustment Algorithm. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
