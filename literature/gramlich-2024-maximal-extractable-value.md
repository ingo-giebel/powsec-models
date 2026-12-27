---
title: "Maximal extractable value: Current understanding, categorization, and open research questions"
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
reference_key: "gramlich-2024-maximal-extractable-value"
---
# Maximal extractable value: Current understanding, categorization, and open research questions

This record registers and evaluates *Maximal extractable value: Current understanding, categorization, and open research questions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gramlich, V., Jelito, D., & Sedlmeir, J. (2024). *Maximal extractable value: Current understanding, categorization, and open research questions*. Electronic Markets. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/s12525-024-00727-x).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gramlich-2024-maximal-extractable-value",
  "type": "article-journal",
  "title": "Maximal extractable value: Current understanding, categorization, and open research questions",
  "author": [
    {
      "given": "Vincent",
      "family": "Gramlich"
    },
    {
      "given": "Dennis",
      "family": "Jelito"
    },
    {
      "given": "Johannes",
      "family": "Sedlmeir"
    }
  ],
  "container-title": "Electronic Markets",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://doi.org/10.1007/s12525-024-00727-x",
  "DOI": "10.1007/s12525-024-00727-x"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/s12525-024-00727-x`, OpenAlex `W4403108749`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `51` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `895456` bytes, SHA-256 `ebe555cdf1517e96ab9bbcb895c9331ddcfcf5305eca86593b25c2758413693e`) and full registry metadata snapshot (SHA-256 `a5a3ff5629e4b2a92f4c21dbda4e3a6f19a1e7bd132c81c21e44e50e338489e9`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
