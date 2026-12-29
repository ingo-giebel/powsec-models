---
title: "Unpacking Maximum Extractable Value on Polygon: A Study on Atomic Arbitrage"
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
reference_key: "vostrikov-2025-unpacking-maximum-value"
---
# Unpacking Maximum Extractable Value on Polygon: A Study on Atomic Arbitrage

This record registers and evaluates *Unpacking Maximum Extractable Value on Polygon: A Study on Atomic Arbitrage* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vostrikov, D., Madhwal, Y., Seoev, A., Smirnova, A., Yanovich, Y., Smirnov, A., & Gorgadze, V. (2025). *Unpacking Maximum Extractable Value on Polygon: A Study on Atomic Arbitrage*. IEEE International Conference on Blockchain and Cryptocurrency (ICBC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/icbc64466.2025.11185092).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vostrikov-2025-unpacking-maximum-value",
  "type": "paper-conference",
  "title": "Unpacking Maximum Extractable Value on Polygon: A Study on Atomic Arbitrage",
  "author": [
    {
      "given": "Daniil",
      "family": "Vostrikov"
    },
    {
      "given": "Yash",
      "family": "Madhwal"
    },
    {
      "given": "Andrey",
      "family": "Seoev"
    },
    {
      "given": "Anastasiia",
      "family": "Smirnova"
    },
    {
      "given": "Yury",
      "family": "Yanovich"
    },
    {
      "given": "Alexey",
      "family": "Smirnov"
    },
    {
      "given": "Vladimir",
      "family": "Gorgadze"
    }
  ],
  "container-title": "IEEE International Conference on Blockchain and Cryptocurrency (ICBC)",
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
  "URL": "https://doi.org/10.1109/icbc64466.2025.11185092",
  "DOI": "10.1109/icbc64466.2025.11185092"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/icbc64466.2025.11185092`, arXiv `2508.21473`, OpenAlex `W4414909451`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `6` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `472990` bytes, SHA-256 `0abdb3ff978f36a3cb4add3d5fe44f8754ccc1c633861f1735efca16bc8e57c5`) and full registry metadata snapshot (SHA-256 `9ebe0199cabd74def5619cddb39e7743ae241a075b1ba20dd5a720d23720324d`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
