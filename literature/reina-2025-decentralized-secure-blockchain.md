---
title: "Decentralized and Secure Blockchain Solution for Tamper-Proof Logging Events"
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
reference_key: "reina-2025-decentralized-secure-blockchain"
---
# Decentralized and Secure Blockchain Solution for Tamper-Proof Logging Events

This record registers and evaluates *Decentralized and Secure Blockchain Solution for Tamper-Proof Logging Events* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Morillo Reina, J. D., & Mateo Sanguino, T. J. (2025). *Decentralized and Secure Blockchain Solution for Tamper-Proof Logging Events*. Future Internet. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/fi17030108).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "reina-2025-decentralized-secure-blockchain",
  "type": "article-journal",
  "title": "Decentralized and Secure Blockchain Solution for Tamper-Proof Logging Events",
  "author": [
    {
      "given": "Juan Diego",
      "family": "Morillo Reina"
    },
    {
      "given": "T. J.",
      "family": "Mateo Sanguino"
    }
  ],
  "container-title": "Future Internet",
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
  "URL": "https://doi.org/10.3390/fi17030108",
  "DOI": "10.3390/fi17030108"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/fi17030108`, OpenAlex `W4408122017`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `38` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f88812dcbec2ddd42808a2212054301cf3bdff2b6cfcae47b55b3c71f3206aa9`) are staged outside version control under gitignored `literature/downloads/metadata/reina-2025-decentralized-secure-blockchain.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `79/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
