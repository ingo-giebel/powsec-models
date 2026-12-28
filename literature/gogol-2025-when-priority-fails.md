---
title: "When Priority Fails: Revert-Based MEV on Fast-Finality Rollups"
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
reference_key: "gogol-2025-when-priority-fails"
---
# When Priority Fails: Revert-Based MEV on Fast-Finality Rollups

This record registers and evaluates *When Priority Fails: Revert-Based MEV on Fast-Finality Rollups* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Gogol, K. M., Schneider, M., & Tessone, C. J. (2025). *When Priority Fails: Revert-Based MEV on Fast-Finality Rollups*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2506.01462).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "gogol-2025-when-priority-fails",
  "type": "report",
  "title": "When Priority Fails: Revert-Based MEV on Fast-Finality Rollups",
  "author": [
    {
      "given": "Krzysztof M.",
      "family": "Gogol"
    },
    {
      "given": "Manvir",
      "family": "Schneider"
    },
    {
      "given": "Claudio Juan",
      "family": "Tessone"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2506.01462",
  "DOI": "10.48550/arxiv.2506.01462"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2506.01462`, arXiv `2506.01462`, OpenAlex `W4415249941`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `13` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1648451` bytes, SHA-256 `e5b70c254270f0b1e3745ffb1d12e651233bf2a200fbdf4f8bb84ba20c26d775`) and full registry metadata snapshot (SHA-256 `46cfa3c837e0a13dbddffe5b1c7d9ae9c3ea9dbaefe0a68768faa4eb2ec568c0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `15/25`, coupled-model relevance `17/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
