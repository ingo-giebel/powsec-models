---
title: "Resonance: Transaction Fees for Heterogeneous Computation"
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
reference_key: "bahrani-2024-resonance-transaction-fees"
---
# Resonance: Transaction Fees for Heterogeneous Computation

This record registers and evaluates *Resonance: Transaction Fees for Heterogeneous Computation* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bahrani, M., & Durvasula, N. (2024). *Resonance: Transaction Fees for Heterogeneous Computation*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2411.11789).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bahrani-2024-resonance-transaction-fees",
  "type": "report",
  "title": "Resonance: Transaction Fees for Heterogeneous Computation",
  "author": [
    {
      "given": "Maryam",
      "family": "Bahrani"
    },
    {
      "given": "Naveen",
      "family": "Durvasula"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2411.11789",
  "DOI": "10.48550/arxiv.2411.11789"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2411.11789`, arXiv `2411.11789`, OpenAlex `W4404573296`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `322758` bytes, SHA-256 `83b322bf5d6b4ee9a5c5aaff21644843c7fe6a196f6596fa4915f4560c30d200`) and full registry metadata snapshot (SHA-256 `e85b8eb93de76b769687d5d4f77338a6f7fad37abccc4751cf0cc59de6be0d2c`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
