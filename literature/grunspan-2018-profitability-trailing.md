---
title: "On Profitability of Trailing Mining"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "grunspan-2018-profitability-trailing"
---
# On Profitability of Trailing Mining

This record registers and evaluates *On Profitability of Trailing Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grunspan, C., & Pérez-Marco, R. (2018). *On Profitability of Trailing Mining*. arXiv Preprint (1811.09322). Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1811.09322).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grunspan-2018-profitability-trailing",
  "type": "report",
  "title": "On Profitability of Trailing Mining",
  "author": [
    {
      "given": "Cyril",
      "family": "Grunspan"
    },
    {
      "given": "Ricardo",
      "family": "P\u00e9rez-Marco"
    }
  ],
  "container-title": "arXiv Preprint (1811.09322)",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://arxiv.org/abs/1811.09322",
  "DOI": "10.48550/arxiv.1811.09322"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1811.09322`, arXiv `1811.09322`). Inspected abstract and bibliographic scope (443 characters of registry abstract text; `50` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `454010` bytes, SHA-256 `1b044accda8206cac7437bdcd3c11931ad9ee8e4020b54e4fc69fdef3c335871`) and full registry metadata snapshot (SHA-256 `4ec7e3b40177db9289518a9676f5b9cfad8f5cc4cd3a3e53b08043e31abb4810`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Grunspan & Perez-Marco (2018) trailing-mining strategies exploiting difficulty adjustment. Methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
