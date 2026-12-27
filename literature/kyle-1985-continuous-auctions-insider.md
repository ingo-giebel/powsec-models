---
title: "Continuous Auctions and Insider Trading"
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
reference_key: "kyle-1985-continuous-auctions-insider"
---
# Continuous Auctions and Insider Trading

This record registers and evaluates *Continuous Auctions and Insider Trading* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kyle, A. S. (1985). *Continuous Auctions and Insider Trading*. Econometrica. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2307/1913210).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kyle-1985-continuous-auctions-insider",
  "type": "article-journal",
  "title": "Continuous Auctions and Insider Trading",
  "author": [
    {
      "given": "Albert S.",
      "family": "Kyle"
    }
  ],
  "container-title": "Econometrica",
  "issued": {
    "date-parts": [
      [
        1985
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
  "URL": "https://doi.org/10.2307/1913210",
  "DOI": "10.2307/1913210"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2307/1913210`, OpenAlex `W2050031929`). Inspected registry bibliographic record, venue classification, and citation metadata (`11187` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `e84c61644789b824a2400a7fa29b5ce3a8971571899c7a56db435cf5b84dd8ba`) are staged outside version control under gitignored `literature/downloads/metadata/kyle-1985-continuous-auctions-insider.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Kyle (1985) Econometrica linear price-impact lambda and market depth foundation. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
