---
title: "The Evolution of Blockchain: from Lit to Dark"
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
reference_key: "capponi-2022-evolution-blockchain-lit"
---
# The Evolution of Blockchain: from Lit to Dark

This record registers and evaluates *The Evolution of Blockchain: from Lit to Dark* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Capponi, A., Jia, R., & Wang, Y. (2022). *The Evolution of Blockchain: from Lit to Dark*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/2202.05779), DOI [10.48550/arxiv.2202.05779](https://doi.org/10.48550/arxiv.2202.05779).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "capponi-2022-evolution-blockchain-lit",
  "type": "report",
  "title": "The Evolution of Blockchain: from Lit to Dark",
  "author": [
    {
      "given": "Agostino",
      "family": "Capponi"
    },
    {
      "given": "Ruizhe",
      "family": "Jia"
    },
    {
      "given": "Ye",
      "family": "Wang"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2202.05779",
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
  "URL": "https://arxiv.org/abs/2202.05779",
  "DOI": "10.48550/arxiv.2202.05779"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.2202.05779`, arXiv `2202.05779`). Inspected abstract and bibliographic scope (897 characters of registry abstract text; `43` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `841102` bytes, SHA-256 `1719866e596843ee9a498e7b49bf0a68106f3cb0e9bdc869d14c43954cee6cd9`) and full registry metadata snapshot (SHA-256 `24b0a128027a554bbdb5f37542479f2656c6ac68b63dc85a3f268364b5e23c02`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Capponi, Jia, & Wang (2022) public mempool vs. private dark-venue transaction routing and MEV mitigation (distinct from Capponi-Olafsson-Alsabah ASIC hardware concentration). Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
