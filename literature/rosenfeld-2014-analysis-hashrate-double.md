---
title: "Analysis of Hashrate-Based Double Spending"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "rosenfeld-2014-analysis-hashrate-double"
---
# Analysis of Hashrate-Based Double Spending

This record registers and evaluates *Analysis of Hashrate-Based Double Spending* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rosenfeld, M. (2014). *Analysis of Hashrate-Based Double Spending*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1402.2009), DOI [10.48550/arxiv.1402.2009](https://doi.org/10.48550/arxiv.1402.2009).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rosenfeld-2014-analysis-hashrate-double",
  "type": "report",
  "title": "Analysis of Hashrate-Based Double Spending",
  "author": [
    {
      "given": "Meni",
      "family": "Rosenfeld"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1402.2009",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://arxiv.org/abs/1402.2009",
  "DOI": "10.48550/arxiv.1402.2009"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1402.2009`, arXiv `1402.2009`). Inspected abstract and bibliographic scope (536 characters of registry abstract text; `524` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `298985` bytes, SHA-256 `b09f07af51eb57e6fc817cb81f9ab5bd11065ce02cff0656f8f20951e16cad70`) and full registry metadata snapshot (SHA-256 `e3bce0c07a7ff11e7daacdcaee16d6833ee76461f24d420cbc12118528310987`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Rosenfeld (2014) analytical negative-binomial double-spending success probabilities. Pillar methodological boundary: Stationary Poisson or constant-hashrate analytical proofs understate transient vulnerability-window dilation when exogenous price crashes simultaneously force leveraged miner curtailment before the next 2016-block retarget clamp.
