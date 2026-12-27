---
title: "Maximal Extractable Value in Decentralized Finance: Taxonomy, Detection, and Mitigation"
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
reference_key: "materwala-2025-maximal-extractable-value"
---
# Maximal Extractable Value in Decentralized Finance: Taxonomy, Detection, and Mitigation

This record registers and evaluates *Maximal Extractable Value in Decentralized Finance: Taxonomy, Detection, and Mitigation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Materwala, H., Naik, S. M., Taha, A., Abed, T. A., & Svetinović, D. (2025). *Maximal Extractable Value in Decentralized Finance: Taxonomy, Detection, and Mitigation*. IEEE Transactions on Services Computing. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/tsc.2025.3620604).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "materwala-2025-maximal-extractable-value",
  "type": "article-journal",
  "title": "Maximal Extractable Value in Decentralized Finance: Taxonomy, Detection, and Mitigation",
  "author": [
    {
      "given": "Huned",
      "family": "Materwala"
    },
    {
      "given": "Shraddha M.",
      "family": "Naik"
    },
    {
      "given": "Aya",
      "family": "Taha"
    },
    {
      "given": "Tala Abdulrahman",
      "family": "Abed"
    },
    {
      "given": "Davor",
      "family": "Svetinovi\u0107"
    }
  ],
  "container-title": "IEEE Transactions on Services Computing",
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
  "URL": "https://doi.org/10.1109/tsc.2025.3620604",
  "DOI": "10.1109/tsc.2025.3620604"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/tsc.2025.3620604`, arXiv `2411.03327`, OpenAlex `W4415124261`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `25` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `b3a0ca6d285b5f859c5c3b17facded1e792d6893f959a01ef133a0c50b92a7ab`) are staged outside version control under gitignored `literature/downloads/metadata/materwala-2025-maximal-extractable-value.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
