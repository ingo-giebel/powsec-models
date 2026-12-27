---
title: "Ordinals Inscription Theory and Runes Fungible-Token Protocol Specification (Block 840,000)"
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
reference_key: "rodarmor-2024-ordinals-runes-protocol-spec"
---
# Ordinals Inscription Theory and Runes Fungible-Token Protocol Specification (Block 840,000)

This record registers and evaluates *Ordinals Inscription Theory and Runes Fungible-Token Protocol Specification (Block 840,000)* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rodarmor, C. (2024). *Ordinals Inscription Theory and Runes Fungible-Token Protocol Specification (Block 840,000)*. ordinals/ord Reference Documentation (overview.md & runes.md). Retrieved December 7, 2026, from [primary source](https://github.com/ordinals/ord/blob/master/docs/src/runes.md).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rodarmor-2024-ordinals-runes-protocol-spec",
  "type": "standard",
  "title": "Ordinals Inscription Theory and Runes Fungible-Token Protocol Specification (Block 840,000)",
  "author": [
    {
      "given": "Casey",
      "family": "Rodarmor"
    }
  ],
  "container-title": "ordinals/ord Reference Documentation (overview.md & runes.md)",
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
  "URL": "https://github.com/ordinals/ord/blob/master/docs/src/runes.md"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/ordinals/ord/blob/master/docs/src/runes.md`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `5604` bytes, SHA-256 `382a62ea6d29d6ebf47e653b20b31ae0b1a35c380147a97de1e0bde28b7588e7`) and full registry metadata snapshot (SHA-256 `d08e094e3d549381e18e754c82034259018b9edd32c51136154699168653ead5`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `20/25`, coupled-model relevance `22/25`, citation authority `20/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Primary protocol specification for witness-data Ordinals inscriptions and OP-RETURN Runes etchings/mints activated at fourth-halving height 840,000 (April 2024); explains episodic non-monetary fee-ratio surges and motivates the BIP-110 ('reduced-data') signaling episode in the 2023-2026 M1 dataset freeze. Source-specific methodological boundary: Protocol specification for SegWit witness-envelope Ordinals inscriptions and OP_RETURN Runes fungible-token messages (activated at halving block 840,000); defines encoding mechanics while leaving speculative blockspace-demand bursts empirical.
