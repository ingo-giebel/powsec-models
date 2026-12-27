---
title: "Blockchain for the metaverse: Recent advances, taxonomy, and future challenges"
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
reference_key: "yousafzai-2025-blockchain-metaverse-recent"
---
# Blockchain for the metaverse: Recent advances, taxonomy, and future challenges

This record registers and evaluates *Blockchain for the metaverse: Recent advances, taxonomy, and future challenges* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yousafzai, A., Sheeraz, M. M., Pogrebna, G., Crowcroft, J., & Yaqoob, I. (2025). *Blockchain for the metaverse: Recent advances, taxonomy, and future challenges*. Journal of Network and Computer Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jnca.2025.104355).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yousafzai-2025-blockchain-metaverse-recent",
  "type": "article-journal",
  "title": "Blockchain for the metaverse: Recent advances, taxonomy, and future challenges",
  "author": [
    {
      "given": "Abdullah",
      "family": "Yousafzai"
    },
    {
      "given": "Muhammad Mohsan",
      "family": "Sheeraz"
    },
    {
      "given": "Ganna",
      "family": "Pogrebna"
    },
    {
      "given": "Jon",
      "family": "Crowcroft"
    },
    {
      "given": "Ibrar",
      "family": "Yaqoob"
    }
  ],
  "container-title": "Journal of Network and Computer Applications",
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
  "URL": "https://doi.org/10.1016/j.jnca.2025.104355",
  "DOI": "10.1016/j.jnca.2025.104355"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jnca.2025.104355`, OpenAlex `W4414974918`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `11` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d8bda2ac65eaa5cfe7ded42bcc7c30f3b955ea5eef59842d7bfb8cb507443dad`) are staged outside version control under gitignored `literature/downloads/metadata/yousafzai-2025-blockchain-metaverse-recent.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
