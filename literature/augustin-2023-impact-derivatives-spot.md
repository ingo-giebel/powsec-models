---
title: "The Impact of Derivatives on Spot Markets: Evidence from the Introduction of Bitcoin Futures Contracts"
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
reference_key: "augustin-2023-impact-derivatives-spot"
---
# The Impact of Derivatives on Spot Markets: Evidence from the Introduction of Bitcoin Futures Contracts

This record registers and evaluates *The Impact of Derivatives on Spot Markets: Evidence from the Introduction of Bitcoin Futures Contracts* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Augustin, P., Rubtsov, A., & Shin, D. (2023). *The Impact of Derivatives on Spot Markets: Evidence from the Introduction of Bitcoin Futures Contracts*. Management Science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1287/mnsc.2023.4900).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "augustin-2023-impact-derivatives-spot",
  "type": "article-journal",
  "title": "The Impact of Derivatives on Spot Markets: Evidence from the Introduction of Bitcoin Futures Contracts",
  "author": [
    {
      "given": "Patrick",
      "family": "Augustin"
    },
    {
      "given": "Alexey",
      "family": "Rubtsov"
    },
    {
      "given": "Donghwa",
      "family": "Shin"
    }
  ],
  "container-title": "Management Science",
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
  "URL": "https://doi.org/10.1287/mnsc.2023.4900",
  "DOI": "10.1287/mnsc.2023.4900"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1287/mnsc.2023.4900`, OpenAlex `W4386222103`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `67` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `d330cfd1637750efc0ea01fc38115aeafe458d700398624d490dcf8243043e15`) are staged outside version control under gitignored `literature/downloads/metadata/augustin-2023-impact-derivatives-spot.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
