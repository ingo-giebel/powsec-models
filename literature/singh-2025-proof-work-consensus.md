---
title: "Proof-of-work consensus by quantum sampling"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "singh-2025-proof-work-consensus"
---
# Proof-of-work consensus by quantum sampling

This record registers and evaluates *Proof-of-work consensus by quantum sampling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Singh, D., Muraleedharan, G., Fu, B., Cheng, C.-M., Roussy Newton, N., Rohde, P. P., & Brennen, G. K. (2025). *Proof-of-work consensus by quantum sampling*. Quantum Science and Technology. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1088/2058-9565/adae2b).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "singh-2025-proof-work-consensus",
  "type": "article-journal",
  "title": "Proof-of-work consensus by quantum sampling",
  "author": [
    {
      "given": "Deepesh",
      "family": "Singh"
    },
    {
      "given": "Gopikrishnan",
      "family": "Muraleedharan"
    },
    {
      "given": "Boxiang",
      "family": "Fu"
    },
    {
      "given": "Chen-Mou",
      "family": "Cheng"
    },
    {
      "given": "Nicolas",
      "family": "Roussy Newton"
    },
    {
      "given": "Peter P.",
      "family": "Rohde"
    },
    {
      "given": "Gavin K.",
      "family": "Brennen"
    }
  ],
  "container-title": "Quantum Science and Technology",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1088/2058-9565/adae2b",
  "DOI": "10.1088/2058-9565/adae2b"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1088/2058-9565/adae2b`, arXiv `2305.19865`, OpenAlex `W4406789505`). Inspected abstract and bibliographic scope (1178 characters of registry abstract text; `27` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `af487f66164ff3ed76c27152030851f0c50cbb15ef21e5b4480666baf5f7d1d2`) are staged outside version control under gitignored `literature/downloads/metadata/singh-2025-proof-work-consensus.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
