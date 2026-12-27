---
title: "Neural Hawkes: non-parametric estimation in high dimension and causality analysis in cryptocurrency markets"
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
reference_key: "fabre-2025-neural-hawkes-non"
---
# Neural Hawkes: non-parametric estimation in high dimension and causality analysis in cryptocurrency markets

This record registers and evaluates *Neural Hawkes: non-parametric estimation in high dimension and causality analysis in cryptocurrency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fabre, T., & Toke, I. M. (2025). *Neural Hawkes: non-parametric estimation in high dimension and causality analysis in cryptocurrency markets*. Quantitative Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/14697688.2025.2477673).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fabre-2025-neural-hawkes-non",
  "type": "article-journal",
  "title": "Neural Hawkes: non-parametric estimation in high dimension and causality analysis in cryptocurrency markets",
  "author": [
    {
      "given": "Timothee",
      "family": "Fabre"
    },
    {
      "given": "Ioane Muni",
      "family": "Toke"
    }
  ],
  "container-title": "Quantitative Finance",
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
  "URL": "https://doi.org/10.1080/14697688.2025.2477673",
  "DOI": "10.1080/14697688.2025.2477673"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/14697688.2025.2477673`, arXiv `2401.09361`, OpenAlex `W4409214459`). Inspected abstract and bibliographic scope (1043 characters of registry abstract text; `8` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `3419739` bytes, SHA-256 `293f8369605cfc72a3f1dd3c9e3c70208e46fa0368604eaf31cee0bfcdfbf476`) and full registry metadata snapshot (SHA-256 `17a843bea2fac43944d91bce26aff2ccdccdc11202cf9c446f6a67765c79110f`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `76/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
