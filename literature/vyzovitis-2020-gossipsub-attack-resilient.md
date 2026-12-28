---
title: "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "vyzovitis-2020-gossipsub-attack-resilient"
---
# GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks

This record registers and evaluates *GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Vyzovitis, D., Napora, Y., McCormick, D., Dias, D., & Psaras, Y. (2020). *GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2007.02754).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vyzovitis-2020-gossipsub-attack-resilient",
  "type": "report",
  "title": "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks",
  "author": [
    {
      "given": "Dimitris",
      "family": "Vyzovitis"
    },
    {
      "given": "Yusef",
      "family": "Napora"
    },
    {
      "given": "Dirk",
      "family": "McCormick"
    },
    {
      "given": "David",
      "family": "Dias"
    },
    {
      "given": "Yiannis",
      "family": "Psaras"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.48550/arxiv.2007.02754",
  "DOI": "10.48550/arxiv.2007.02754"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2007.02754`, arXiv `2007.02754`, OpenAlex `W3040251122`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `100` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1092003` bytes, SHA-256 `a926c8e6741a4268745d46fedbd753bf686380a86f4e3d69bfcb3c90138de01c`) and full registry metadata snapshot (SHA-256 `74d3332954637fc010dbf1117664d6c1c3bc6df48d30e7cbe605bb03e1b541f7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `15/25`, coupled-model relevance `16/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
