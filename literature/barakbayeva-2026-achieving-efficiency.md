---
title: "Achieving Efficiency, Security, Trustlessness and Optimality in Blockchain-Based Protocols"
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
reference_key: "barakbayeva-2026-achieving-efficiency"
---
# Achieving Efficiency, Security, Trustlessness and Optimality in Blockchain-Based Protocols

This record registers and evaluates *Achieving Efficiency, Security, Trustlessness and Optimality in Blockchain-Based Protocols* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Barakbayeva, T. (2026). *Achieving Efficiency, Security, Trustlessness and Optimality in Blockchain-Based Protocols*. The Hong Kong University of Science and Technology (Thesis). Retrieved December 7, 2026, from [primary source](https://doi.org/10.14711/thesis-hdl176006).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "barakbayeva-2026-achieving-efficiency",
  "type": "thesis",
  "title": "Achieving Efficiency, Security, Trustlessness and Optimality in Blockchain-Based Protocols",
  "author": [
    {
      "given": "Togzhan",
      "family": "Barakbayeva"
    }
  ],
  "container-title": "The Hong Kong University of Science and Technology (Thesis)",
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
  "URL": "https://doi.org/10.14711/thesis-hdl176006",
  "DOI": "10.14711/thesis-hdl176006"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.14711/thesis-hdl176006`, OpenAlex `W7220888301`). Inspected abstract and bibliographic scope (704 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3104419` bytes, SHA-256 `a33d7ce21d750227da7b1a630d076bb6b817c38262735fdb4854ea9ca9dbca50`) and full registry metadata snapshot (SHA-256 `e755d8a7edf20b8abf27b30b92b220962064580b1d4cc5aa2915c6c974517424`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
