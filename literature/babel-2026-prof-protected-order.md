---
title: "PROF: Protected Order Flow in a Profit-Seeking World"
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
reference_key: "babel-2026-prof-protected-order"
---
# PROF: Protected Order Flow in a Profit-Seeking World

This record registers and evaluates *PROF: Protected Order Flow in a Profit-Seeking World* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Babel, K., Jean-Louis, N., Ji, Y., Misra, U., Kelkar, M., Mudiyanselage, K. Y., Miller, A., & Juels, A. (2026). *PROF: Protected Order Flow in a Profit-Seeking World*. IEEE European Symposium on Security and Privacy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/eurosp68448.2026.00034).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "babel-2026-prof-protected-order",
  "type": "paper-conference",
  "title": "PROF: Protected Order Flow in a Profit-Seeking World",
  "author": [
    {
      "given": "Kushal",
      "family": "Babel"
    },
    {
      "given": "Nerla",
      "family": "Jean-Louis"
    },
    {
      "given": "Yan",
      "family": "Ji"
    },
    {
      "given": "Ujval",
      "family": "Misra"
    },
    {
      "given": "Mahimna",
      "family": "Kelkar"
    },
    {
      "given": "Kosala Yapa",
      "family": "Mudiyanselage"
    },
    {
      "given": "Andrew",
      "family": "Miller"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "IEEE European Symposium on Security and Privacy",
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
  "URL": "https://doi.org/10.1109/eurosp68448.2026.00034",
  "DOI": "10.1109/eurosp68448.2026.00034"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/eurosp68448.2026.00034`, arXiv `2408.02303`, OpenAlex `W4403369866`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `16` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2251593` bytes, SHA-256 `28430d5bf91bee365cdda8b92ddbed4abb2b40a63729d079088fa91e4fa6ed4c`) and full registry metadata snapshot (SHA-256 `2d52060940977ce2cf656a884e20ceb646c38503ef84dd7b6e1d671beee635a6`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
