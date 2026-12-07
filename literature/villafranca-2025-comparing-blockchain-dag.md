---
title: "Comparing blockchain and DAG technologies for smart agriculture traceability in terms of efficiency and latency"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "villafranca-2025-comparing-blockchain-dag"
---
# Comparing blockchain and DAG technologies for smart agriculture traceability in terms of efficiency and latency

This record registers and evaluates *Comparing blockchain and DAG technologies for smart agriculture traceability in terms of efficiency and latency* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Villafranca, A., Tasic, I. A. B., Gallegos‐Cedillo, V. M., Giménez, A., Jesús, O. R., Fernández, J. A., & Cano, M. (2025). *Comparing blockchain and DAG technologies for smart agriculture traceability in terms of efficiency and latency*. Simulation Modeling Practice and Theory. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.simpat.2025.103131).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "villafranca-2025-comparing-blockchain-dag",
  "type": "article-journal",
  "title": "Comparing blockchain and DAG technologies for smart agriculture traceability in terms of efficiency and latency",
  "author": [
    {
      "given": "Antonio",
      "family": "Villafranca"
    },
    {
      "given": "Igor Alexander Bello",
      "family": "Tasic"
    },
    {
      "given": "Victor M.",
      "family": "Gallegos\u2010Cedillo"
    },
    {
      "given": "Almudena",
      "family": "Gim\u00e9nez"
    },
    {
      "given": "Ochoa Rego",
      "family": "Jes\u00fas"
    },
    {
      "given": "Juan Antonio",
      "family": "Fern\u00e1ndez"
    },
    {
      "given": "Maria\u2010Dolores",
      "family": "Cano"
    }
  ],
  "container-title": "Simulation Modeling Practice and Theory",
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
  "URL": "https://doi.org/10.1016/j.simpat.2025.103131",
  "DOI": "10.1016/j.simpat.2025.103131"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.simpat.2025.103131`, OpenAlex `W4410077777`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `16` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `66d1d88e18f22fe4f8032a398a54af954449542bf5f83d0add057b70c544fcea`) are staged outside version control under gitignored `literature/downloads/metadata/villafranca-2025-comparing-blockchain-dag.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
