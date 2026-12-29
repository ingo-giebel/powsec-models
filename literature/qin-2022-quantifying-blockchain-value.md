---
title: "Quantifying Blockchain Extractable Value: How dark is the forest?"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "qin-2022-quantifying-blockchain-value"
---
# Quantifying Blockchain Extractable Value: How dark is the forest?

This record registers and evaluates *Quantifying Blockchain Extractable Value: How dark is the forest?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Qin, K., Zhou, L., & Gervais, A. (2022). *Quantifying Blockchain Extractable Value: How dark is the forest?*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp46214.2022.9833734).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "qin-2022-quantifying-blockchain-value",
  "type": "paper-conference",
  "title": "Quantifying Blockchain Extractable Value: How dark is the forest?",
  "author": [
    {
      "given": "Kaihua",
      "family": "Qin"
    },
    {
      "given": "Liyi",
      "family": "Zhou"
    },
    {
      "given": "Arthur",
      "family": "Gervais"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp46214.2022.9833734",
  "DOI": "10.1109/sp46214.2022.9833734"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp46214.2022.9833734`, arXiv `2101.05511`, OpenAlex `W3120405143`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `521` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2872624` bytes, SHA-256 `37f05b397525c8bf1acc64adb66a25b712302775ace13ce1b96124e312827358`) and full registry metadata snapshot (SHA-256 `bb4d345d2eb54fe670cdc1c31afac27beaca3288f25450f38d0d85ba26a48a73`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Qin-Zhou-Gervais S&P'22 quantifying blockchain extractable value and consensus-layer reorg risk. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
