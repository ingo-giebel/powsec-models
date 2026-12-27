---
title: "DATUM: Decentralized Alternative Templates for Universal Mining"
document_type: "reference-record"
status: "current"
version: "0.1.4"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "ocean-2024-datum-decentralized-template-protocol"
---
# DATUM: Decentralized Alternative Templates for Universal Mining

This record registers and evaluates *DATUM: Decentralized Alternative Templates for Universal Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

OCEAN Mining (2024). *DATUM: Decentralized Alternative Templates for Universal Mining*. OCEAN-xyz/datum_gateway Reference Implementation & Protocol. Retrieved December 7, 2026, from [primary source](https://github.com/OCEAN-xyz/datum_gateway).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ocean-2024-datum-decentralized-template-protocol",
  "type": "standard",
  "title": "DATUM: Decentralized Alternative Templates for Universal Mining",
  "author": [
    {
      "literal": "OCEAN Mining"
    }
  ],
  "container-title": "OCEAN-xyz/datum_gateway Reference Implementation & Protocol",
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
  "URL": "https://github.com/OCEAN-xyz/datum_gateway"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `Protocol Specification` (canonical URL `https://github.com/OCEAN-xyz/datum_gateway`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by Protocol Specification; normative protocol/technical artifact, `n/a` scholarly citation-index count, authority scored by deployment and normative specification status). A verified local artifact (`text/plain`, `14603` bytes, SHA-256 `2ab47934b4ff0e3c8a85d4646a3511c7ea67a9ca0043ae9731b2f1ba3f6a4d7a`) and full registry metadata snapshot (SHA-256 `1e19bea37439243afa75ac39a2c439a691a45f0dcf6d1fc93c7a6d70e197988a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `22/25`, coupled-model relevance `25/25`, citation authority `20/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Relevant to pooled block-template control. The protocol describes local template construction; it does not quantify miner adoption or incentive thresholds. Specific anchor note: DATUM allows pooled miners to construct block templates locally as an alternative to Stratum V2 Job Declaration, not as an implementation of it. Source-specific methodological boundary: Decentralized pool-gateway protocol specification (DATUM) enabling local bitcoind block-template construction on participating pools such as OCEAN; protocol capability on a pool does not imply 100% miner-constructed templates or Stratum V2 Job Declaration adoption.
