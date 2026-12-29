---
title: "Liquefaction: Privately Liquefying Blockchain Assets"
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
reference_key: "austgen-2025-liquefaction-privately-assets"
---
# Liquefaction: Privately Liquefying Blockchain Assets

This record registers and evaluates *Liquefaction: Privately Liquefying Blockchain Assets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Austgen, J., Fábrega, A., Kelkar, M., Vilardell, D., Allen, S., Babel, K., Yu, J., & Juels, A. (2025). *Liquefaction: Privately Liquefying Blockchain Assets*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp61157.2025.00156).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "austgen-2025-liquefaction-privately-assets",
  "type": "paper-conference",
  "title": "Liquefaction: Privately Liquefying Blockchain Assets",
  "author": [
    {
      "given": "James",
      "family": "Austgen"
    },
    {
      "given": "Andr\u00e9s",
      "family": "F\u00e1brega"
    },
    {
      "given": "Mahimna",
      "family": "Kelkar"
    },
    {
      "given": "Dani",
      "family": "Vilardell"
    },
    {
      "given": "Sarah",
      "family": "Allen"
    },
    {
      "given": "Kushal",
      "family": "Babel"
    },
    {
      "given": "Jay",
      "family": "Yu"
    },
    {
      "given": "Ari",
      "family": "Juels"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp61157.2025.00156",
  "DOI": "10.1109/sp61157.2025.00156"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp61157.2025.00156`, arXiv `2412.02634`, OpenAlex `W4411337326`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `606242` bytes, SHA-256 `2a969942f35e0b58474607335f6d7c7c9cf9021db9aacff3e9f9db8f1e659aa8`) and full registry metadata snapshot (SHA-256 `5a4098d9fcd66e300f506925c21004a26eb68ef05b3340d0f08278a84f770995`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
