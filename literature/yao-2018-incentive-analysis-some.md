---
title: "An Incentive Analysis of some Bitcoin Fee Designs"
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
reference_key: "yao-2018-incentive-analysis-some"
---
# An Incentive Analysis of some Bitcoin Fee Designs

This record registers and evaluates *An Incentive Analysis of some Bitcoin Fee Designs* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yao, A. C. (2018). *An Incentive Analysis of some Bitcoin Fee Designs*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1811.02351), DOI [10.48550/arxiv.1811.02351](https://doi.org/10.48550/arxiv.1811.02351).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yao-2018-incentive-analysis-some",
  "type": "report",
  "title": "An Incentive Analysis of some Bitcoin Fee Designs",
  "author": [
    {
      "given": "Andrew Chi-Chih",
      "family": "Yao"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1811.02351",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://arxiv.org/abs/1811.02351",
  "DOI": "10.48550/arxiv.1811.02351"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1811.02351`, arXiv `1811.02351`). Inspected abstract and bibliographic scope (1152 characters of registry abstract text; `46` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `164320` bytes, SHA-256 `42063c59d4c89acbad6cede518012ff5c486adbef88c2d22dd4805740791f8f1`) and full registry metadata snapshot (SHA-256 `1d9b1a617913dbea3673ae9e6e19ab5dd30f401b5ebb09bd201faf337649c8df`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Yao (2018) near-monopolist coalition incentive-compatibility analysis of EIP-1559/TFM rules. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
