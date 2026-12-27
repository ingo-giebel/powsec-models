---
title: "BIP 341: Taproot: SegWit Version 1 Spending Rules"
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
reference_key: "bip-0341-taproot-segwit-v1"
---
# BIP 341: Taproot: SegWit Version 1 Spending Rules

This record registers and evaluates *BIP 341: Taproot: SegWit Version 1 Spending Rules* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wuille, P., Nick, J., & Towns, A. (2020). *BIP 341: Taproot: SegWit Version 1 Spending Rules*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0341.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0341-taproot-segwit-v1",
  "type": "standard",
  "title": "BIP 341: Taproot: SegWit Version 1 Spending Rules",
  "author": [
    {
      "given": "Pieter",
      "family": "Wuille"
    },
    {
      "given": "Jonas",
      "family": "Nick"
    },
    {
      "given": "Anthony",
      "family": "Towns"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0341.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0341.mediawiki`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `44162` bytes, SHA-256 `463690d4c409587759c0ff6e8b8fc3a2bf6cb2cdda0c06ff193d317e0ed898ec`) and full registry metadata snapshot (SHA-256 `3ee91f6b6aa1dc7d8374dbeb231addf7bd69197588e0fe025c3e6925d51c4262`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Defines Tapscript witness envelopes later utilized by inscription protocols driving Engine 4 blockspace-demand shocks. Source-specific methodological boundary: Normative SegWit v1 Taproot consensus specification enabling witness-discounted script-path envelopes and Speedy Trial activation parameters; defines script validation and weight accounting without bounding non-monetary witness data demand.
