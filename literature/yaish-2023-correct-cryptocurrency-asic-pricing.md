---
title: "Correct Cryptocurrency ASIC Pricing: Are Miners Overpaying?"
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
reference_key: "yaish-2023-correct-cryptocurrency-asic-pricing"
---
# Correct Cryptocurrency ASIC Pricing: Are Miners Overpaying?

This record registers and evaluates *Correct Cryptocurrency ASIC Pricing: Are Miners Overpaying?* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yaish, A., & Zohar, A. (2023). *Correct Cryptocurrency ASIC Pricing: Are Miners Overpaying?*. 5th Conference on Advances in Financial Technologies (LIPIcs Vol. 282). Retrieved December 7, 2026, from [primary source](https://doi.org/10.4230/LIPIcs.AFT.2023.2).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yaish-2023-correct-cryptocurrency-asic-pricing",
  "type": "paper-conference",
  "title": "Correct Cryptocurrency ASIC Pricing: Are Miners Overpaying?",
  "author": [
    {
      "given": "Aviv",
      "family": "Yaish"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
    }
  ],
  "container-title": "5th Conference on Advances in Financial Technologies (LIPIcs Vol. 282)",
  "issued": {
    "date-parts": [
      [
        2023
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
  "URL": "https://doi.org/10.4230/LIPIcs.AFT.2023.2",
  "DOI": "10.4230/lipics.aft.2023.2"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `DataCite` (DOI `10.4230/lipics.aft.2023.2`, arXiv `2002.11064`, OpenAlex `W7223747938`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by DataCite; `9` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1160250` bytes, SHA-256 `19a86fd363b1caa076ddf6f60c1b940a76fa792f1a1865f843fae3323ab48bc3`) and full registry metadata snapshot (SHA-256 `948c8c4311e0cbac150ce39177db6410c388cebada114b96c3a605785762e5e0`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P03`** (*Miner Balance Sheets, Energy Grid Curtailment, and AI/HPC Reallocation*), supporting **Engine 2 (Heterogeneous miner cohorts, PPA/demand-response, debt revolvers, and AI/HPC pivot)** across **M1 (10-Q/10-K & AI-beta corpus), M2 (Gate M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Grounds cohort-level ASIC efficiency curves, real-options mothballing and hysteresis, power-purchase agreement (PPA) demand-response credits, working-capital revolver covenants, forced treasury BTC sales, and irreversible datacenter capacity reallocation toward AI/HPC workloads. Specific anchor note: Yaish & Zohar (AFT 2023) real-options and replicating-portfolio valuation of Bitcoin ASIC hardware under endogenous difficulty adjustment and embedded shutdown optionality. Source-specific methodological boundary: Real-options and rational-pricing empirical analysis of SHA-256 ASIC hardware secondary markets; treats BTC exchange rates and difficulty paths as exogenous state processes without endogenous miner-liquidation price impact.
