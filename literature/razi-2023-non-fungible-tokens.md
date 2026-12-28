---
title: "Non-Fungible Tokens (NFTs)—Survey of Current Applications, Evolution, and Future Directions"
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
reference_key: "razi-2023-non-fungible-tokens"
---
# Non-Fungible Tokens (NFTs)—Survey of Current Applications, Evolution, and Future Directions

This record registers and evaluates *Non-Fungible Tokens (NFTs)—Survey of Current Applications, Evolution, and Future Directions* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Razi, Q., Devrani, A., Abhyankar, H., Chalapathi, G. S. S., Hassija, V., & Guizani, M. (2023). *Non-Fungible Tokens (NFTs)—Survey of Current Applications, Evolution, and Future Directions*. IEEE Open Journal of the Communications Society. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/ojcoms.2023.3343926).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "razi-2023-non-fungible-tokens",
  "type": "article-journal",
  "title": "Non-Fungible Tokens (NFTs)\u2014Survey of Current Applications, Evolution, and Future Directions",
  "author": [
    {
      "given": "Qaiser",
      "family": "Razi"
    },
    {
      "given": "Aryan",
      "family": "Devrani"
    },
    {
      "given": "Harshal",
      "family": "Abhyankar"
    },
    {
      "given": "G. S. S.",
      "family": "Chalapathi"
    },
    {
      "given": "Vikas",
      "family": "Hassija"
    },
    {
      "given": "Mohsen",
      "family": "Guizani"
    }
  ],
  "container-title": "IEEE Open Journal of the Communications Society",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.1109/ojcoms.2023.3343926",
  "DOI": "10.1109/ojcoms.2023.3343926"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/ojcoms.2023.3343926`, OpenAlex `W4389891229`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `107` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1934947` bytes, SHA-256 `340b66ff5cabeac9605b75e715d74fe873ea096d17b76fa7f1777527b81a4589`) and full registry metadata snapshot (SHA-256 `a790a6af3ec0184c480e0785a47023033a9b5c6c2057f7b7e20f9e04bf861bb1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
