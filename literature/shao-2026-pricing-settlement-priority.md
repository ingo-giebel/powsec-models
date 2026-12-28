---
title: "Pricing Settlement Priority: Structural Evidence from Bitcoin Transaction Fees"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "shao-2026-pricing-settlement-priority"
---
# Pricing Settlement Priority: Structural Evidence from Bitcoin Transaction Fees

This record registers and evaluates *Pricing Settlement Priority: Structural Evidence from Bitcoin Transaction Fees* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Shao, E. (2026). *Pricing Settlement Priority: Structural Evidence from Bitcoin Transaction Fees*. SSRN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.7175218).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "shao-2026-pricing-settlement-priority",
  "type": "report",
  "title": "Pricing Settlement Priority: Structural Evidence from Bitcoin Transaction Fees",
  "author": [
    {
      "given": "Enchuan",
      "family": "Shao"
    }
  ],
  "publisher": "SSRN",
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
  "URL": "https://doi.org/10.2139/ssrn.7175218",
  "DOI": "10.2139/ssrn.7175218"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.7175218`, OpenAlex `W7172265176`). Inspected registry bibliographic record, venue classification, and citation metadata (`0` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `71e12ebc3aac03c131fd80a9f4db8b72f7e3d28434dd89970458d9b9054f6eb2`) are staged outside version control under gitignored `literature/downloads/metadata/shao-2026-pricing-settlement-priority.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `15/25`, coupled-model relevance `24/25`, citation authority `8/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Shao (2026, SSRN 7175218) frontier structural econometric estimation of user delay costs and settlement-priority pricing in Bitcoin transaction-fee auctions; screened with preprint caution. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
