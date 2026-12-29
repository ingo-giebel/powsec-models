---
title: "Selfish & opaque transaction ordering in the Bitcoin blockchain: the case for chain neutrality"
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
reference_key: "messias-2021-selfish-opaque-transaction"
---
# Selfish & opaque transaction ordering in the Bitcoin blockchain: the case for chain neutrality

This record registers and evaluates *Selfish & opaque transaction ordering in the Bitcoin blockchain: the case for chain neutrality* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Messias, J., Alzayat, M., Chandrasekaran, B., Gummadi, K. P., Loiseau, P., & Mislove, A. E. (2021). *Selfish & opaque transaction ordering in the Bitcoin blockchain: the case for chain neutrality*. ACM Internet Measurement Conference (IMC). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1145/3487552.3487823).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "messias-2021-selfish-opaque-transaction",
  "type": "paper-conference",
  "title": "Selfish & opaque transaction ordering in the Bitcoin blockchain: the case for chain neutrality",
  "author": [
    {
      "given": "Johnnatan",
      "family": "Messias"
    },
    {
      "given": "Mohamed",
      "family": "Alzayat"
    },
    {
      "given": "B.",
      "family": "Chandrasekaran"
    },
    {
      "given": "Krishna P.",
      "family": "Gummadi"
    },
    {
      "given": "Patrick",
      "family": "Loiseau"
    },
    {
      "given": "Alan E.",
      "family": "Mislove"
    }
  ],
  "container-title": "ACM Internet Measurement Conference (IMC)",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1145/3487552.3487823",
  "DOI": "10.1145/3487552.3487823"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1145/3487552.3487823`, arXiv `2110.11740`, OpenAlex `W3206951042`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `24` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `93cd44193ef9fca6d81b2489a470c260aceb971068fa403795c60b073ab160dc`) are staged outside version control under gitignored `literature/downloads/metadata/messias-2021-selfish-opaque-transaction.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Messias et al. IMC'21 empirical evidence of out-of-band dark fees and non-feerate block ordering. Pillar methodological boundary: Steady-state queueing approximations assume stationary arrival intensities and can overestimate short-horizon fee rescue if demand evaporates or shifts off-chain during macro liquidity panics.
