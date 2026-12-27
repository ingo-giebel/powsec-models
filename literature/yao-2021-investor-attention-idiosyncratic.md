---
title: "Investor attention and idiosyncratic risk in cryptocurrency markets"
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
reference_key: "yao-2021-investor-attention-idiosyncratic"
---
# Investor attention and idiosyncratic risk in cryptocurrency markets

This record registers and evaluates *Investor attention and idiosyncratic risk in cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Yao, S., Kong, X., Şensoy, A., Akyıldırım, E., & Cheng, F. (2021). *Investor attention and idiosyncratic risk in cryptocurrency markets*. European Journal of Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/1351847x.2021.1989008).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "yao-2021-investor-attention-idiosyncratic",
  "type": "article-journal",
  "title": "Investor attention and idiosyncratic risk in cryptocurrency markets",
  "author": [
    {
      "given": "Shouyu",
      "family": "Yao"
    },
    {
      "given": "Xiaoran",
      "family": "Kong"
    },
    {
      "given": "Ahmet",
      "family": "\u015eensoy"
    },
    {
      "given": "Erdin\u00e7",
      "family": "Aky\u0131ld\u0131r\u0131m"
    },
    {
      "given": "Feiyang",
      "family": "Cheng"
    }
  ],
  "container-title": "European Journal of Finance",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1080/1351847x.2021.1989008",
  "DOI": "10.1080/1351847x.2021.1989008"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/1351847x.2021.1989008`, OpenAlex `W4200182699`). Inspected abstract and bibliographic scope (657 characters of registry abstract text; `35` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c9ef812d6941e01320e062d7d877cc973ac0ffbfac3f34bf3d199e0bf4f23657`) are staged outside version control under gitignored `literature/downloads/metadata/yao-2021-investor-attention-idiosyncratic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
