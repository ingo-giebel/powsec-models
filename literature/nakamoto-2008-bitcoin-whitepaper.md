---
title: "Bitcoin: A Peer-to-Peer Electronic Cash System"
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
reference_key: "nakamoto-2008-bitcoin-whitepaper"
---
# Bitcoin: A Peer-to-Peer Electronic Cash System

This record registers and evaluates *Bitcoin: A Peer-to-Peer Electronic Cash System* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Nakamoto, S. (2008). *Bitcoin: A Peer-to-Peer Electronic Cash System*. Bitcoin.org Cryptography Mailing List Specification. Retrieved December 7, 2026, from [primary source](https://bitcoin.org/bitcoin.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "nakamoto-2008-bitcoin-whitepaper",
  "type": "report",
  "title": "Bitcoin: A Peer-to-Peer Electronic Cash System",
  "author": [
    {
      "given": "Satoshi",
      "family": "Nakamoto"
    }
  ],
  "container-title": "Bitcoin.org Cryptography Mailing List Specification",
  "issued": {
    "date-parts": [
      [
        2008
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
  "URL": "https://bitcoin.org/bitcoin.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://bitcoin.org/bitcoin.pdf`). Inspected abstract and bibliographic scope (119 characters of registry abstract text; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`application/pdf`, `184292` bytes, SHA-256 `b1674191a88ec5cdd733e4240a81803105dc412d6c6708d53ab94fc248f4f553`) and full registry metadata snapshot (SHA-256 `4bd35d1e44414217ace31cea00521f32b47b491e4d1b89c26a7b5558505b33b1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `96/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P01`** (*Nakamoto Consensus and Difficulty Adjustment Dynamics*), supporting **Engine 1 (Discrete 2016-block Poisson epoch & retarget dilation)** across **M1, M2 (Gate M2.2), M3**.

Informs stochastic block-arrival modeling, 2016-block Difficulty Adjustment Algorithm (DAA) response lag, epoch-dilation vulnerability windows under abrupt hashrate drops, timewarp/timestamp bounds, and low-subsidy consensus stability. Specific anchor note: Foundational specification of Proof-of-Work timestamping, longest-chain consensus, and periodic difficulty retargeting. Source-specific methodological boundary: Foundational proof-of-work consensus specification deriving Binomial/Poisson attacker catch-up probabilities under constant difficulty and stationary block arrivals; omits the 2015-interval pow.cpp retarget lag, pool centralization, and balance-sheet feedback loops.
