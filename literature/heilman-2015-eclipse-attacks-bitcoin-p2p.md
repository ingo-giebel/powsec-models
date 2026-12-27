---
title: "Eclipse Attacks on Bitcoin's Peer-to-Peer Network"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "heilman-2015-eclipse-attacks-bitcoin-p2p"
---
# Eclipse Attacks on Bitcoin's Peer-to-Peer Network

This record registers and evaluates *Eclipse Attacks on Bitcoin's Peer-to-Peer Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Heilman, E., Kendler, A., Zohar, A., & Goldberg, S. (2015). *Eclipse Attacks on Bitcoin's Peer-to-Peer Network*. 24th USENIX Security Symposium (USENIX Security 15). Retrieved December 7, 2026, from [primary source](https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/heilman).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "heilman-2015-eclipse-attacks-bitcoin-p2p",
  "type": "paper-conference",
  "title": "Eclipse Attacks on Bitcoin's Peer-to-Peer Network",
  "author": [
    {
      "given": "Ethan",
      "family": "Heilman"
    },
    {
      "given": "Alison",
      "family": "Kendler"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
    },
    {
      "given": "Sharon",
      "family": "Goldberg"
    }
  ],
  "container-title": "24th USENIX Security Symposium (USENIX Security 15)",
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
  "URL": "https://www.usenix.org/conference/usenixsecurity15/technical-sessions/presentation/heilman"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W2950226614`; indexed venue `USENIX Security`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by OpenAlex; `1034` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `975784` bytes, SHA-256 `8ec187494713fbd2f22faabfd968af13e136395065277cf8dc0452021b75be1c`) and full registry metadata snapshot (SHA-256 `4ea790449e89ab22f4a4e8de2de9ed37f76949501d42b44ecdc8f7fb80615d7a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Foundational P2P node-isolation attack demonstrating how monopolizing victim peer tables amplifies effective selfish-mining power, splits mining hashpower, and enables N-confirmation double spends. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
