---
title: "FiberPool: Leveraging Multiple Blockchains for Decentralized Pooled Mining"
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
reference_key: "sakurai-2025-fiberpool-leveraging-multiple"
---
# FiberPool: Leveraging Multiple Blockchains for Decentralized Pooled Mining

This record registers and evaluates *FiberPool: Leveraging Multiple Blockchains for Decentralized Pooled Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sakurai, A., & Shudo, K. (2025). *FiberPool: Leveraging Multiple Blockchains for Decentralized Pooled Mining*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2501.15459).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sakurai-2025-fiberpool-leveraging-multiple",
  "type": "report",
  "title": "FiberPool: Leveraging Multiple Blockchains for Decentralized Pooled Mining",
  "author": [
    {
      "given": "Akira",
      "family": "Sakurai"
    },
    {
      "given": "Kazuyuki",
      "family": "Shudo"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.48550/arxiv.2501.15459",
  "DOI": "10.48550/arxiv.2501.15459"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2501.15459`, arXiv `2501.15459`, OpenAlex `W4406880618`). Inspected abstract and bibliographic scope (1077 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1310615` bytes, SHA-256 `a4116063f476d2c8776fa418e6186499fe7c59ee121ac281463729397909c9f3`) and full registry metadata snapshot (SHA-256 `35b3eb92061a61f44b6482f289f300bddbd6d42a61e534119017e20a064f6755`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `71/100`: methodological rigor `15/25`, coupled-model relevance `18/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
