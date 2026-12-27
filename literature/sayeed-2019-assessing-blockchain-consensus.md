---
title: "Assessing Blockchain Consensus and Security Mechanisms against the 51% Attack"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sayeed-2019-assessing-blockchain-consensus"
---
# Assessing Blockchain Consensus and Security Mechanisms against the 51% Attack

This record registers and evaluates *Assessing Blockchain Consensus and Security Mechanisms against the 51% Attack* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sayeed, S., & Marco-Gisbert, H. (2019). *Assessing Blockchain Consensus and Security Mechanisms against the 51% Attack*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app9091788).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sayeed-2019-assessing-blockchain-consensus",
  "type": "article-journal",
  "title": "Assessing Blockchain Consensus and Security Mechanisms against the 51% Attack",
  "author": [
    {
      "given": "Sarwar",
      "family": "Sayeed"
    },
    {
      "given": "H\u00e9ctor",
      "family": "Marco-Gisbert"
    }
  ],
  "container-title": "Applied Sciences",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.3390/app9091788",
  "DOI": "10.3390/app9091788"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app9091788`, OpenAlex `W2943517060`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `487` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c5c7257537e63d8f1603b30d2183611c07af1e0c8b78d9214760bed72a7a1a6c`) are staged outside version control under gitignored `literature/downloads/metadata/sayeed-2019-assessing-blockchain-consensus.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
