---
title: "How Markets Slowly Digest Changes in Supply and Demand"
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
reference_key: "bouchaud-2009-how-markets-slowly"
---
# How Markets Slowly Digest Changes in Supply and Demand

This record registers and evaluates *How Markets Slowly Digest Changes in Supply and Demand* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bouchaud, J., Farmer, J. D., & Lillo, F. (2009). *How Markets Slowly Digest Changes in Supply and Demand*. In *Handbook of Financial Markets: Dynamics and Evolution*. Elsevier. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/b978-012374258-2.50006-3).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bouchaud-2009-how-markets-slowly",
  "type": "chapter",
  "title": "How Markets Slowly Digest Changes in Supply and Demand",
  "author": [
    {
      "given": "Jean\u2010Philippe",
      "family": "Bouchaud"
    },
    {
      "given": "J. Doyne",
      "family": "Farmer"
    },
    {
      "given": "Fabrizio",
      "family": "Lillo"
    }
  ],
  "container-title": "Handbook of Financial Markets: Dynamics and Evolution",
  "publisher": "Elsevier",
  "issued": {
    "date-parts": [
      [
        2009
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
  "URL": "https://doi.org/10.1016/b978-012374258-2.50006-3",
  "DOI": "10.1016/b978-012374258-2.50006-3"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/b978-012374258-2.50006-3`, OpenAlex `W2103368690`). Inspected registry bibliographic record, venue classification, and citation metadata (`571` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9dd8a293b07dfc5bdb5814d229b4b08d2ab0f0d10872a40939314e38b9e559df`) are staged outside version control under gitignored `literature/downloads/metadata/bouchaud-2009-how-markets-slowly.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Bouchaud-Farmer-Lillo (2009) slow digestion of supply/demand and transient propagator impact. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
