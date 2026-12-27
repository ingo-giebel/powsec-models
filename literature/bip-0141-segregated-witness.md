---
title: "BIP 141: Segregated Witness (Consensus Layer)"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0141-segregated-witness"
---
# BIP 141: Segregated Witness (Consensus Layer)

This record registers and evaluates *BIP 141: Segregated Witness (Consensus Layer)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Lombrozo, E., Lau, J., & Wuille, P. (2015). *BIP 141: Segregated Witness (Consensus Layer)*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0141.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0141-segregated-witness",
  "type": "standard",
  "title": "BIP 141: Segregated Witness (Consensus Layer)",
  "author": [
    {
      "given": "Eric",
      "family": "Lombrozo"
    },
    {
      "given": "Johnson",
      "family": "Lau"
    },
    {
      "given": "Pieter",
      "family": "Wuille"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0141.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0141.mediawiki`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `26314` bytes, SHA-256 `d72409335872a32494f75e7547589abf4b3b23b6beebe6bc6999c7a84b135e2c`) and full registry metadata snapshot (SHA-256 `3b0fcebd632ff46107971681da6d0dc6d39cda21987ed426253fe115f3b17cb0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Defines the 4,000,000 weight-unit (4 MWU) block capacity constraint and witness discount governing Engine 4 fee auctions. Source-specific methodological boundary: Normative consensus specification defining the 4,000,000 weight-unit (4 MWU) block capacity limit and 1:4 witness-to-base byte discount; fixes physical blockspace geometry while leaving fee-bidding demand and inscription utilization exogenous.
