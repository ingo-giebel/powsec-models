---
title: "Liquidity and Market Microstructure of Tokenized Carbon Assets Trading in Blockchain-Based Voluntary Carbon Markets: A Mean-Centered MMRM with HAC Corrections"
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
reference_key: "sukamulya-2026-liquidity-market-tokenized"
---
# Liquidity and Market Microstructure of Tokenized Carbon Assets Trading in Blockchain-Based Voluntary Carbon Markets: A Mean-Centered MMRM with HAC Corrections

This record registers and evaluates *Liquidity and Market Microstructure of Tokenized Carbon Assets Trading in Blockchain-Based Voluntary Carbon Markets: A Mean-Centered MMRM with HAC Corrections* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sukamulya, S., & Kusuma, V. T. (2026). *Liquidity and Market Microstructure of Tokenized Carbon Assets Trading in Blockchain-Based Voluntary Carbon Markets: A Mean-Centered MMRM with HAC Corrections*. Journal of risk and financial management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/jrfm19050331).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sukamulya-2026-liquidity-market-tokenized",
  "type": "article-journal",
  "title": "Liquidity and Market Microstructure of Tokenized Carbon Assets Trading in Blockchain-Based Voluntary Carbon Markets: A Mean-Centered MMRM with HAC Corrections",
  "author": [
    {
      "given": "Sukmawati",
      "family": "Sukamulya"
    },
    {
      "given": "Veronica Tri",
      "family": "Kusuma"
    }
  ],
  "container-title": "Journal of risk and financial management",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.3390/jrfm19050331",
  "DOI": "10.3390/jrfm19050331"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/jrfm19050331`, OpenAlex `W7160194849`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fb7ede2e8ec085d118f1f6bb5d3098f0f2317e9f5e767163abd66a2a7f8f4e8d`) are staged outside version control under gitignored `literature/downloads/metadata/sukamulya-2026-liquidity-market-tokenized.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
