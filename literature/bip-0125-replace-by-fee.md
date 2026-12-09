---
title: "BIP 125: Opt-in Full Replace-by-Fee Signaling"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-09"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bip-0125-replace-by-fee"
---
# BIP 125: Opt-in Full Replace-by-Fee Signaling

This record registers and evaluates *BIP 125: Opt-in Full Replace-by-Fee Signaling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Harding, D., & Todd, P. (2015). *BIP 125: Opt-in Full Replace-by-Fee Signaling*. Bitcoin Improvement Proposals Repository. Retrieved December 7, 2026, from [primary source](https://raw.githubusercontent.com/bitcoin/bips/master/bip-0125.mediawiki).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bip-0125-replace-by-fee",
  "type": "standard",
  "title": "BIP 125: Opt-in Full Replace-by-Fee Signaling",
  "author": [
    {
      "given": "David",
      "family": "Harding"
    },
    {
      "given": "Peter",
      "family": "Todd"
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
  "URL": "https://raw.githubusercontent.com/bitcoin/bips/master/bip-0125.mediawiki"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://raw.githubusercontent.com/bitcoin/bips/master/bip-0125.mediawiki`). Inspected abstract and bibliographic scope (103 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `9569` bytes, SHA-256 `da53c6f77100581b715befcfcb2e84adc672d205628a4219c77106f66978aad2`) and full registry metadata snapshot (SHA-256 `15ad828caf6911be73169bf6c46ea08f413e71af49471ba31f7be64f092d5c4a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P04`** (*Mempool Congestion, Transaction-Fee Auctions, and Blockspace Demand*), supporting **Engine 4 (Priority-tiered mempool queue, fee-eviction floor, and soft-fork demand shocks)** across **M1, M2 (Gate M2.2), M3**.

Specifies queueing-theoretic congestion equilibria, generalized first-price fee bidding by impatient users, non-monetary inscription/token blockspace demand shifts, and endogenous fee-revenue stabilization during block-interval dilation. Specific anchor note: Defines mempool fee-bumping replacement increments governing impatient-user bid escalation in Engine 4. Source-specific methodological boundary: Normative node mempool replacement policy specification requiring higher absolute fee and feerate for opt-in transaction replacement; defines relay policy rather than consensus validity or Core v28.0 default full-RBF behavior.
