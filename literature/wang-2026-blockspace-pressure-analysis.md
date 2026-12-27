---
title: "Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains"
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
reference_key: "wang-2026-blockspace-pressure-analysis"
---
# Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains

This record registers and evaluates *Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wang, W., Saraf, A., Heimbach, L., Babel, K., & Zhang, F. (2026). *Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains*. Proceedings of the ACM on Measurement and Analysis of Computing Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3857363).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wang-2026-blockspace-pressure-analysis",
  "type": "article-journal",
  "title": "Blockspace Under Pressure: An Analysis of Spam MEV on High-Throughput Blockchains",
  "author": [
    {
      "given": "Wenhao",
      "family": "Wang"
    },
    {
      "given": "Aditya",
      "family": "Saraf"
    },
    {
      "given": "Lioba",
      "family": "Heimbach"
    },
    {
      "given": "Kushal",
      "family": "Babel"
    },
    {
      "given": "Fan",
      "family": "Zhang"
    }
  ],
  "container-title": "Proceedings of the ACM on Measurement and Analysis of Computing Systems",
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
  "URL": "https://doi.org/10.1145/3857363",
  "DOI": "10.1145/3857363"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3857363`, arXiv `2604.00234`, OpenAlex `W7148583123`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `7` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f28c2235f09cfb584d22153a48ad3b034ab72613c47895f0806df2062f834c07`) are staged outside version control under gitignored `literature/downloads/metadata/wang-2026-blockspace-pressure-analysis.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
