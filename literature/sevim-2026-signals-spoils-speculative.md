---
title: "Signals and Spoils: Speculative Oracle Extractable Value in the Era of Cross-Chain Interoperability"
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
reference_key: "sevim-2026-signals-spoils-speculative"
---
# Signals and Spoils: Speculative Oracle Extractable Value in the Era of Cross-Chain Interoperability

This record registers and evaluates *Signals and Spoils: Speculative Oracle Extractable Value in the Era of Cross-Chain Interoperability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sevim, H. O., & Torres, C. F. (2026). *Signals and Spoils: Speculative Oracle Extractable Value in the Era of Cross-Chain Interoperability*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2606.03434).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sevim-2026-signals-spoils-speculative",
  "type": "report",
  "title": "Signals and Spoils: Speculative Oracle Extractable Value in the Era of Cross-Chain Interoperability",
  "author": [
    {
      "given": "Hasret Ozan",
      "family": "Sevim"
    },
    {
      "given": "Christof Ferreira",
      "family": "Torres"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2606.03434",
  "DOI": "10.48550/arxiv.2606.03434"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2606.03434`, arXiv `2606.03434`, OpenAlex `W7163399478`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1071325` bytes, SHA-256 `22183a3a5f14d41e4ea0c8839d85dca345c3d26cbe83c9e5379ee48cd7337aa4`) and full registry metadata snapshot (SHA-256 `fb3fea27257193f41da5d01be4394db04820d6b6c155279c6d3cca72bdba132b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
