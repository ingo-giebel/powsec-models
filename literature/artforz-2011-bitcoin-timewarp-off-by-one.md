---
title: "Disclosure of Bitcoin's 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability"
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
reference_key: "artforz-2011-bitcoin-timewarp-off-by-one"
---
# Disclosure of Bitcoin's 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability

This record registers and evaluates *Disclosure of Bitcoin's 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

ArtForz (2011). *Disclosure of Bitcoin's 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability*. Bitcoin Forum Technical Disclosure (Topic 43692). Retrieved December 7, 2026, from [primary source](https://bitcointalk.org/index.php?topic=43692.0).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "artforz-2011-bitcoin-timewarp-off-by-one",
  "type": "report",
  "title": "Disclosure of Bitcoin's 2015-Interval Retarget Off-by-One and Timewarp Timestamp Vulnerability",
  "author": [
    {
      "literal": "ArtForz"
    }
  ],
  "container-title": "Bitcoin Forum Technical Disclosure (Topic 43692)",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://bitcointalk.org/index.php?topic=43692.0"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Historical Security Disclosure` (canonical URL `https://bitcointalk.org/index.php?topic=43692.0`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Historical Security Disclosure; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/html`, `109431` bytes, SHA-256 `ed0138718b99cae7649a5245fe5f6c80472c48cd46b60f4e7ee2e78ee9cf1fce`) and full registry metadata snapshot (SHA-256 `abc81d9c512ad6c0a759f0c7fffadfdea1c5e555d97a4f01251d1f673cc7dac4`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `18/25`, coupled-model relevance `25/25`, citation authority `20/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Primary 2011 technical disclosure demonstrating how Bitcoin's intra-epoch 2015-block timestamp span omits the inter-epoch boundary transition, enabling majority-hashpower timewarp difficulty suppression subsequently targeted by BIP-94 and BIP-54. Source-specific methodological boundary: Normative consensus-vulnerability disclosure identifying the 2015-interval retarget off-by-one span and timestamp-manipulation mechanics; defines the protocol defect boundary rather than an endogenous economic equilibrium across miner balance sheets or market liquidity.
