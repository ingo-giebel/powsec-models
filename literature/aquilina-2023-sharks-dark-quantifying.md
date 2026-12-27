---
title: "Sharks in the dark: Quantifying HFT dark pool latency arbitrage"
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
reference_key: "aquilina-2023-sharks-dark-quantifying"
---
# Sharks in the dark: Quantifying HFT dark pool latency arbitrage

This record registers and evaluates *Sharks in the dark: Quantifying HFT dark pool latency arbitrage* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Aquilina, M., Foley, S., O’Neill, P., & Ruf, T. (2023). *Sharks in the dark: Quantifying HFT dark pool latency arbitrage*. Journal of Economic Dynamics and Control. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jedc.2023.104786).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "aquilina-2023-sharks-dark-quantifying",
  "type": "article-journal",
  "title": "Sharks in the dark: Quantifying HFT dark pool latency arbitrage",
  "author": [
    {
      "given": "Matteo",
      "family": "Aquilina"
    },
    {
      "given": "Sean",
      "family": "Foley"
    },
    {
      "given": "Peter",
      "family": "O\u2019Neill"
    },
    {
      "given": "Thomas",
      "family": "Ruf"
    }
  ],
  "container-title": "Journal of Economic Dynamics and Control",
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
  "URL": "https://doi.org/10.1016/j.jedc.2023.104786",
  "DOI": "10.1016/j.jedc.2023.104786"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jedc.2023.104786`, OpenAlex `W4388451794`). Inspected abstract and bibliographic scope (745 characters of registry abstract text; `19` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `504c68993c7d1bf619e3effd6a00df81bc8e11b203cdee3f0ba10e69e482e254`) are staged outside version control under gitignored `literature/downloads/metadata/aquilina-2023-sharks-dark-quantifying.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
