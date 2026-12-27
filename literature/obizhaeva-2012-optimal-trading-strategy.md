---
title: "Optimal trading strategy and supply/demand dynamics"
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
reference_key: "obizhaeva-2012-optimal-trading-strategy"
---
# Optimal trading strategy and supply/demand dynamics

This record registers and evaluates *Optimal trading strategy and supply/demand dynamics* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Obizhaeva, A. A., & Wang, J. (2013). *Optimal trading strategy and supply/demand dynamics*. Journal of Financial Markets, *16*(1), 1-32. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.finmar.2012.09.001).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "obizhaeva-2012-optimal-trading-strategy",
  "type": "article-journal",
  "title": "Optimal trading strategy and supply/demand dynamics",
  "author": [
    {
      "given": "Anna A.",
      "family": "Obizhaeva"
    },
    {
      "given": "Jiang",
      "family": "Wang"
    }
  ],
  "container-title": "Journal of Financial Markets",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.1016/j.finmar.2012.09.001",
  "DOI": "10.1016/j.finmar.2012.09.001",
  "volume": "16",
  "issue": "1",
  "page": "1-32"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.finmar.2012.09.001`, OpenAlex `W3023274588`). Inspected registry bibliographic record, venue classification, and citation metadata (`714` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `61d3e869955965d3e370b4d5d2e3923ddf3ba9381fa603f29d927adab467e4c0`) are staged outside version control under gitignored `literature/downloads/metadata/obizhaeva-2012-optimal-trading-strategy.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Obizhaeva & Wang (2013) limit-order-book exponential resilience recovery after block trades. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
