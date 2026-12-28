---
title: "BIP 431: Topology Restrictions for Pinning (TRUC)"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0431-truc-topology-restrictions"
---
# BIP 431: Topology Restrictions for Pinning (TRUC)

This record registers and evaluates *BIP 431: Topology Restrictions for Pinning (TRUC)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Zhao, G. (2024). *BIP 431: Topology Restrictions for Pinning (TRUC)*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0431.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0431-truc-topology-restrictions",
  "type": "standard",
  "title": "BIP 431: Topology Restrictions for Pinning (TRUC)",
  "author": [
    {
      "given": "Gloria",
      "family": "Zhao"
    }
  ],
  "container-title": "Bitcoin Improvement Proposals Repository",
  "issued": {
    "date-parts": [
      [
        2024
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0431.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0431.mediawiki`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `27577` bytes, SHA-256 `0d1420a7f26f3e6be002da06bc8afae358b25ec468d32dccf2ea086bd8f95f5a`) and full registry metadata snapshot (SHA-256 `3254e5338aab68f50e46eda63707cd8b26f3aa3aabc83bd7472f1db19a0ce98f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Bounds mempool pinning vectors for time-sensitive settlement transactions during congested Engine 4 epochs. Source-specific methodological boundary: Normative mempool policy specification (Topologically Restricted Until Confirmation, v3) bounding 1-parent-1-child package sizes to prevent pinning; governs relay policy for ephemeral anchor fee-bumping rather than consensus transaction validity.
