---
title: "Timing Games: Probabilistic backrunning and spam"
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
reference_key: "mazorra-2026-timing-games-probabilistic"
---
# Timing Games: Probabilistic backrunning and spam

This record registers and evaluates *Timing Games: Probabilistic backrunning and spam* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Mazorra, B., Schlegel, J. C., & Mamageishvili, A. (2026). *Timing Games: Probabilistic backrunning and spam*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2602.22032).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "mazorra-2026-timing-games-probabilistic",
  "type": "report",
  "title": "Timing Games: Probabilistic backrunning and spam",
  "author": [
    {
      "given": "Bruno",
      "family": "Mazorra"
    },
    {
      "given": "Jan Christoph",
      "family": "Schlegel"
    },
    {
      "given": "Akaki",
      "family": "Mamageishvili"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2602.22032",
  "DOI": "10.48550/arxiv.2602.22032"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2602.22032`, arXiv `2602.22032`, OpenAlex `W7131637900`). Inspected abstract and bibliographic scope (738 characters of registry abstract text; `7` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `727532` bytes, SHA-256 `1440f7f2bea002630120405ebb0b3e63f5b8b9c69e15e77e94c86f8ba1bd0200`) and full registry metadata snapshot (SHA-256 `33a05bca77a7fc6d0e7614a81310613bcde2801f28438d9dfdba3fe1788385cb`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
