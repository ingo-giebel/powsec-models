---
title: "Bitcoin Core version 28.0 Release Notes: Default Full-RBF, TRUC (BIP-431), Pay-to-Anchor, and Opportunistic 1p1c Package Relay"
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
reference_key: "bitcoin-core-2024-v28-full-rbf-package-relay"
---
# Bitcoin Core version 28.0 Release Notes: Default Full-RBF, TRUC (BIP-431), Pay-to-Anchor, and Opportunistic 1p1c Package Relay

This record registers and evaluates *Bitcoin Core version 28.0 Release Notes: Default Full-RBF, TRUC (BIP-431), Pay-to-Anchor, and Opportunistic 1p1c Package Relay* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bitcoin Core Developers (2024). *Bitcoin Core version 28.0 Release Notes: Default Full-RBF, TRUC (BIP-431), Pay-to-Anchor, and Opportunistic 1p1c Package Relay*. Bitcoin Core Repository (doc/release-notes/release-notes-28.0.md). Retrieved December 7, 2026, from [primary source](https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-28.0.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bitcoin-core-2024-v28-full-rbf-package-relay",
  "type": "standard",
  "title": "Bitcoin Core version 28.0 Release Notes: Default Full-RBF, TRUC (BIP-431), Pay-to-Anchor, and Opportunistic 1p1c Package Relay",
  "author": [
    {
      "literal": "Bitcoin Core Developers"
    }
  ],
  "container-title": "Bitcoin Core Repository (doc/release-notes/release-notes-28.0.md)",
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
  "URL": "https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-28.0.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Bitcoin Core` (canonical URL `https://github.com/bitcoin/bitcoin/blob/master/doc/release-notes/release-notes-28.0.md`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Bitcoin Core; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `14573` bytes, SHA-256 `41b1b718cf2ff8b7e4e79fcc7f0f26e04b4a2335a0d85e9d19e97ae43314618b`) and full registry metadata snapshot (SHA-256 `ac522189f8d9c3f93228751cbedc8c528700e693ff4c7cbeee07610cdad2c2cc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Normative mempool-policy milestone enabling 'mempoolfullrbf=1' by default alongside TRUC (BIP-431), Pay-to-Anchor (BIP-433), and 1-parent-1-child package relay preceding cluster-mempool linearization; governs Engine 4 fee-replacement and eviction-floor rules across the 2024-2026 dataset freeze. Source-specific methodological boundary: Normative reference-client release specification enabling mempoolfullrbf=1 by default alongside TRUC (BIP-431), Pay-to-Anchor (BIP-433), and 1p1c package relay; governs default relay policy on upgraded nodes without enforcing uniform policy across private or non-upgraded miners.
