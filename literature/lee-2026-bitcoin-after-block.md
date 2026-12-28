---
title: "Bitcoin After Block Rewards"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "lee-2026-bitcoin-after-block"
---
# Bitcoin After Block Rewards

This record registers and evaluates *Bitcoin After Block Rewards* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lee, J. (2026). *Bitcoin After Block Rewards* (Working paper). Texas A&M University. Retrieved December 7, 2026, from [primary source](https://hdl.handle.net/1969.1/1612772).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lee-2026-bitcoin-after-block",
  "type": "report",
  "title": "Bitcoin After Block Rewards",
  "author": [
    {
      "given": "Junhyuk",
      "family": "Lee"
    }
  ],
  "publisher": "Texas A&M University",
  "genre": "Working paper",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://hdl.handle.net/1969.1/1612772"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W7236523463`). Inspected abstract and bibliographic scope (1084 characters of registry abstract text; `0` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c500e3150c12df2d7998644e6ca0d4074e6f902e4db4c70371f7de26e4914c7b`) are staged outside version control under gitignored `literature/downloads/metadata/lee-2026-bitcoin-after-block.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `20/25`, citation authority `8/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Lee (2026, SSRN 6796958) frontier post-subsidy equilibrium evaluation of Bitcoin PoW security sustainability after block rewards decay; unrefereed working paper screened with preprint caution. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
