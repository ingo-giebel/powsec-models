---
title: "BitcoinF: Achieving Fairness For Bitcoin In Transaction Fee Only Model"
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
reference_key: "siddiqui-2020-bitcoinf-achieving-fairness"
---
# BitcoinF: Achieving Fairness For Bitcoin In Transaction Fee Only Model

This record registers and evaluates *BitcoinF: Achieving Fairness For Bitcoin In Transaction Fee Only Model* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Siddiqui, S., Vanahalli, G., & Gujar, S. (2020). *BitcoinF: Achieving Fairness For Bitcoin In Transaction Fee Only Model*. Adaptive Agents and Multi-Agents Systems. Retrieved December 7, 2026, from [primary source](https://doi.org/10.65109/ldjp8583).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "siddiqui-2020-bitcoinf-achieving-fairness",
  "type": "paper-conference",
  "title": "BitcoinF: Achieving Fairness For Bitcoin In Transaction Fee Only Model",
  "author": [
    {
      "given": "Shoeb",
      "family": "Siddiqui"
    },
    {
      "given": "Ganesh",
      "family": "Vanahalli"
    },
    {
      "given": "Sujit",
      "family": "Gujar"
    }
  ],
  "container-title": "Adaptive Agents and Multi-Agents Systems",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.65109/ldjp8583",
  "DOI": "10.65109/ldjp8583"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.65109/ldjp8583`, arXiv `2003.00801`, OpenAlex `W3037888666`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `18` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `466094` bytes, SHA-256 `03c394cd3aa742f15901fdedf6739e5e15a57b8759cdaa4b96cbd46f25fec0b4`) and full registry metadata snapshot (SHA-256 `ea87ab17945ebb9b87134869082263262af655f4b7b491b08cf99619b6cdc514`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
