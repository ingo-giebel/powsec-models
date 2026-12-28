---
title: "Models used to characterise blockchain features. A systematic literature review and bibliometric analysis"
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
reference_key: "rico-2023-models-used-characterise"
---
# Models used to characterise blockchain features. A systematic literature review and bibliometric analysis

This record registers and evaluates *Models used to characterise blockchain features. A systematic literature review and bibliometric analysis* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rico-Peña, J. J., Arguedas-Sanz, R., & López-Martín, C. (2023). *Models used to characterise blockchain features. A systematic literature review and bibliometric analysis*. Technovation. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.technovation.2023.102711).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rico-2023-models-used-characterise",
  "type": "article-journal",
  "title": "Models used to characterise blockchain features. A systematic literature review and bibliometric analysis",
  "author": [
    {
      "given": "Juan Jes\u00fas",
      "family": "Rico-Pe\u00f1a"
    },
    {
      "given": "Raquel",
      "family": "Arguedas-Sanz"
    },
    {
      "given": "Carmen",
      "family": "L\u00f3pez-Mart\u00edn"
    }
  ],
  "container-title": "Technovation",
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
  "URL": "https://doi.org/10.1016/j.technovation.2023.102711",
  "DOI": "10.1016/j.technovation.2023.102711"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.technovation.2023.102711`, OpenAlex `W4320518807`). Inspected abstract and bibliographic scope (1199 characters of registry abstract text; `44` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `450a7d7eb6d19cb6d85c4ee0d4e457f5fccf28cf542d0e815d2a24047423c7b7`) are staged outside version control under gitignored `literature/downloads/metadata/rico-2023-models-used-characterise.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
