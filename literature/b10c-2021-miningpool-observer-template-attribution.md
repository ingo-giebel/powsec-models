---
title: "miningpool-observer: Template-Fingerprinting and Proxy-Pool Consolidation Methodology for Bitcoin Mining Pools"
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
reference_key: "b10c-2021-miningpool-observer-template-attribution"
---
# miningpool-observer: Template-Fingerprinting and Proxy-Pool Consolidation Methodology for Bitcoin Mining Pools

This record registers and evaluates *miningpool-observer: Template-Fingerprinting and Proxy-Pool Consolidation Methodology for Bitcoin Mining Pools* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

0xb10c (2021). *miningpool-observer: Template-Fingerprinting and Proxy-Pool Consolidation Methodology for Bitcoin Mining Pools*. 0xb10c/miningpool-observer Open-Source Measurement Corpus. Retrieved December 7, 2026, from [primary source](https://github.com/0xb10c/miningpool-observer).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "b10c-2021-miningpool-observer-template-attribution",
  "type": "standard",
  "title": "miningpool-observer: Template-Fingerprinting and Proxy-Pool Consolidation Methodology for Bitcoin Mining Pools",
  "author": [
    {
      "literal": "0xb10c"
    }
  ],
  "container-title": "0xb10c/miningpool-observer Open-Source Measurement Corpus",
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
  "URL": "https://github.com/0xb10c/miningpool-observer"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Measurement Corpus` (canonical URL `https://github.com/0xb10c/miningpool-observer`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Measurement Corpus; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `2462` bytes, SHA-256 `da24316efa831d8dbd8b43b2e7ee9f9c0331352a8d352a139b39f5abe3ba98fe`) and full registry metadata snapshot (SHA-256 `f155723cf3f1e81687f60a8c385a0604dea4ea5f31d0dd8ee655d7559cef8646`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Empirical coinbase-payout, extranonce, and block-template similarity methodology revealing shared template construction across nominally distinct proxy pools (AntPool-affiliated template sharing); primary methodological basis for Engine 3 entity-adjusted HHI vs. nominal coinbase tag shares ('PSM-REQ-006'). Source-specific methodological boundary: Empirical block-template fingerprinting and proxy-pool attribution methodology; consolidates shared-coordinator pool entities from coinbase and template signatures up to an unattributed residual share bounded by disjoint vs. dominant-entity concentration intervals.
