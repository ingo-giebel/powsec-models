---
title: "A Systematic Review of Security Innovations in Decentralized Finance (DeFi) Using Blockchain Technology"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "kareem-2025-systematic-review-security"
---
# A Systematic Review of Security Innovations in Decentralized Finance (DeFi) Using Blockchain Technology

This record registers and evaluates *A Systematic Review of Security Innovations in Decentralized Finance (DeFi) Using Blockchain Technology* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kareem, C. M., & Shakir, A. C. (2025). *A Systematic Review of Security Innovations in Decentralized Finance (DeFi) Using Blockchain Technology*. Informatica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.31449/inf.v48i33.7990).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kareem-2025-systematic-review-security",
  "type": "article-journal",
  "title": "A Systematic Review of Security Innovations in Decentralized Finance (DeFi) Using Blockchain Technology",
  "author": [
    {
      "given": "Chnar Mohammed",
      "family": "Kareem"
    },
    {
      "given": "Ahmed Chalak",
      "family": "Shakir"
    }
  ],
  "container-title": "Informatica",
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
  "URL": "https://doi.org/10.31449/inf.v48i33.7990",
  "DOI": "10.31449/inf.v48i33.7990"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.31449/inf.v48i33.7990`, OpenAlex `W4414392825`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `09ea7281216726cfd3d2b4030d78888f86702b1e4717a20cb613ef4efbdfbc9d`) are staged outside version control under gitignored `literature/downloads/metadata/kareem-2025-systematic-review-security.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
