---
title: "Carbyne: An ultra-lightweight DoS-resilient mempool for Bitcoin"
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
reference_key: "haq-2025-carbyne-ultra-lightweight"
---
# Carbyne: An ultra-lightweight DoS-resilient mempool for Bitcoin

This record registers and evaluates *Carbyne: An ultra-lightweight DoS-resilient mempool for Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Haq, H. B., Ali, S. T., Salman, A., McCorry, P., & Shahandashti, S. F. (2025). *Carbyne: An ultra-lightweight DoS-resilient mempool for Bitcoin*. Blockchain Research and Applications. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.bcra.2025.100391).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "haq-2025-carbyne-ultra-lightweight",
  "type": "article-journal",
  "title": "Carbyne: An ultra-lightweight DoS-resilient mempool for Bitcoin",
  "author": [
    {
      "given": "Hina Binte",
      "family": "Haq"
    },
    {
      "given": "Syed Taha",
      "family": "Ali"
    },
    {
      "given": "Asad",
      "family": "Salman"
    },
    {
      "given": "Patrick",
      "family": "McCorry"
    },
    {
      "given": "Siamak Fayyaz",
      "family": "Shahandashti"
    }
  ],
  "container-title": "Blockchain Research and Applications",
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
  "URL": "https://doi.org/10.1016/j.bcra.2025.100391",
  "DOI": "10.1016/j.bcra.2025.100391"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.bcra.2025.100391`, arXiv `2504.16089`, OpenAlex `W4414573143`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `1a531f1158ea7a0254bca145be95dd890d6fcdbb049b217bd8103eb4948550a8`) are staged outside version control under gitignored `literature/downloads/metadata/haq-2025-carbyne-ultra-lightweight.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
