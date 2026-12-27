---
title: "Systemic Risk in Financial Networks: A Survey"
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
reference_key: "jackson-2021-systemic-risk-financial"
---
# Systemic Risk in Financial Networks: A Survey

This record registers and evaluates *Systemic Risk in Financial Networks: A Survey* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jackson, M. O., & Pernoud, A. (2021). *Systemic Risk in Financial Networks: A Survey*. Annual Review of Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1146/annurev-economics-083120-111540).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jackson-2021-systemic-risk-financial",
  "type": "article-journal",
  "title": "Systemic Risk in Financial Networks: A Survey",
  "author": [
    {
      "given": "Matthew O.",
      "family": "Jackson"
    },
    {
      "given": "Agathe",
      "family": "Pernoud"
    }
  ],
  "container-title": "Annual Review of Economics",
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
  "URL": "https://doi.org/10.1146/annurev-economics-083120-111540",
  "DOI": "10.1146/annurev-economics-083120-111540"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1146/annurev-economics-083120-111540`, arXiv `2012.12702`, OpenAlex `W3125366430`). Inspected abstract and bibliographic scope (563 characters of registry abstract text; `256` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f5917a26a0e78f9d47e3257484a5b2a71d8b4ec093555624fcd77b94b8fa394c`) are staged outside version control under gitignored `literature/downloads/metadata/jackson-2021-systemic-risk-financial.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `22/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
