---
title: "Evolution of blockchain consensus algorithms: a review on the latest milestones of blockchain consensus algorithms"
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
reference_key: "hussein-2023-evolution-blockchain-review"
---
# Evolution of blockchain consensus algorithms: a review on the latest milestones of blockchain consensus algorithms

This record registers and evaluates *Evolution of blockchain consensus algorithms: a review on the latest milestones of blockchain consensus algorithms* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hussein, Z., Salama, M. A., & El-Rahman, S. A. (2023). *Evolution of blockchain consensus algorithms: a review on the latest milestones of blockchain consensus algorithms*. Cybersecurity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1186/s42400-023-00163-y).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hussein-2023-evolution-blockchain-review",
  "type": "article-journal",
  "title": "Evolution of blockchain consensus algorithms: a review on the latest milestones of blockchain consensus algorithms",
  "author": [
    {
      "given": "Ziad",
      "family": "Hussein"
    },
    {
      "given": "May A.",
      "family": "Salama"
    },
    {
      "given": "Sahar A.",
      "family": "El-Rahman"
    }
  ],
  "container-title": "Cybersecurity",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1186/s42400-023-00163-y",
  "DOI": "10.1186/s42400-023-00163-y"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1186/s42400-023-00163-y`, OpenAlex `W4388302078`). Inspected abstract and bibliographic scope (786 characters of registry abstract text; `171` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `4e67d6ceda05f053b148ffc68a26a18fbd9edf53b5b6dfe08dbb2ca7ca601cfa`) are staged outside version control under gitignored `literature/downloads/metadata/hussein-2023-evolution-blockchain-review.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
