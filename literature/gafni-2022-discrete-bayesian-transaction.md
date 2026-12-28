---
title: "Discrete & Bayesian Transaction Fee Mechanisms"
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
reference_key: "gafni-2022-discrete-bayesian-transaction"
---
# Discrete & Bayesian Transaction Fee Mechanisms

This record registers and evaluates *Discrete & Bayesian Transaction Fee Mechanisms* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gafni, Y., & Yaish, A. (2022). *Discrete & Bayesian Transaction Fee Mechanisms*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2210.07793).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gafni-2022-discrete-bayesian-transaction",
  "type": "report",
  "title": "Discrete & Bayesian Transaction Fee Mechanisms",
  "author": [
    {
      "given": "Yotam",
      "family": "Gafni"
    },
    {
      "given": "Aviv",
      "family": "Yaish"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.48550/arxiv.2210.07793",
  "DOI": "10.48550/arxiv.2210.07793"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2210.07793`, arXiv `2210.07793`, OpenAlex `W4306706462`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `29` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `707546` bytes, SHA-256 `306364bf6674ac1cc0b3c713c112a6006026f369322bc737ca5aacc2c7a2c282`) and full registry metadata snapshot (SHA-256 `966c75f93bd60de2ed71f386eb2cda71071c9e58223760a2f877afcc1613b3be`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Gafni & Yaish (2022) Bayesian and discrete transaction-fee mechanism design limits. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
