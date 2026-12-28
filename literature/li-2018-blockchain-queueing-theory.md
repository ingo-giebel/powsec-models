---
title: "Blockchain Queueing Theory"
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
reference_key: "li-2018-blockchain-queueing-theory"
---
# Blockchain Queueing Theory

This record registers and evaluates *Blockchain Queueing Theory* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Li, Q., Ma, J., & Chang, Y. (2018). *Blockchain Queueing Theory*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1808.01795), DOI [10.48550/arxiv.1808.01795](https://doi.org/10.48550/arxiv.1808.01795).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "li-2018-blockchain-queueing-theory",
  "type": "report",
  "title": "Blockchain Queueing Theory",
  "author": [
    {
      "given": "Quan-Lin",
      "family": "Li"
    },
    {
      "given": "Jing-Yu",
      "family": "Ma"
    },
    {
      "given": "Yan-Xia",
      "family": "Chang"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1808.01795",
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
  "URL": "https://arxiv.org/abs/1808.01795",
  "DOI": "10.48550/arxiv.1808.01795"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1808.01795`, arXiv `1808.01795`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `147` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `289432` bytes, SHA-256 `5adcf63e0c5b103799b45d1af1df68c7aee5c02c464d2e8f80815f42e6e038d8`) and full registry metadata snapshot (SHA-256 `2cf1a40be1ae69e6031e2720744dc9b942691d3a14174a259ef6e61e100f9411`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Li-Ma-Chang (2018) GI/M/b Markov batch-service queueing equilibrium of blockchain mempools. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
