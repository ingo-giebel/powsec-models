---
title: "Impact of Layer-1 Characteristics on Scalability of Layer-2 Semi-Hierarchical Payment Channel Networks"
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
reference_key: "benedetti-2024-impact-layer-scalability"
---
# Impact of Layer-1 Characteristics on Scalability of Layer-2 Semi-Hierarchical Payment Channel Networks

This record registers and evaluates *Impact of Layer-1 Characteristics on Scalability of Layer-2 Semi-Hierarchical Payment Channel Networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Benedetti, M., De Sclavis, F., Galano, G., Giammusso, S., Muci, A., & Nardelli, M. (2024). *Impact of Layer-1 Characteristics on Scalability of Layer-2 Semi-Hierarchical Payment Channel Networks*. CEUR Workshop Proceedings. Retrieved December 7, 2026, from [primary source](https://ceur-ws.org/Vol-3791/paper23.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "benedetti-2024-impact-layer-scalability",
  "type": "paper-conference",
  "title": "Impact of Layer-1 Characteristics on Scalability of Layer-2 Semi-Hierarchical Payment Channel Networks",
  "author": [
    {
      "given": "Marco",
      "family": "Benedetti"
    },
    {
      "given": "Francesco",
      "family": "De Sclavis"
    },
    {
      "given": "Giuseppe",
      "family": "Galano"
    },
    {
      "given": "Sara",
      "family": "Giammusso"
    },
    {
      "given": "Antonio",
      "family": "Muci"
    },
    {
      "given": "Matteo",
      "family": "Nardelli"
    }
  ],
  "container-title": "CEUR Workshop Proceedings",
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
  "URL": "https://ceur-ws.org/Vol-3791/paper23.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W7239585233`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1387940` bytes, SHA-256 `e5a57dfcbac2d8f2f6c47784ecbb5fa615c2063a1dbc19aeb3a455bde0d8bc55`) and full registry metadata snapshot (SHA-256 `f1660f1e32ba5ad53876bbc52c11af131bdb23e0cf9882357d6bed75be43b246`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `66/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
