---
title: "Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets"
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
reference_key: "t-2011-anomalous-price-impact"
---
# Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets

This record registers and evaluates *Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tóth, B., Lempérière, Y., Deremble, C., de Lataillade, J., Kockelkoren, J., & Bouchaud, J. P. (2011). *Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets*. Physical Review X. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1103/physrevx.1.021006).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "t-2011-anomalous-price-impact",
  "type": "article-journal",
  "title": "Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets",
  "author": [
    {
      "given": "Bence",
      "family": "T\u00f3th"
    },
    {
      "given": "Y.",
      "family": "Lemp\u00e9ri\u00e8re"
    },
    {
      "given": "C.",
      "family": "Deremble"
    },
    {
      "given": "Joachim",
      "family": "de Lataillade"
    },
    {
      "given": "Julien",
      "family": "Kockelkoren"
    },
    {
      "given": "J. P.",
      "family": "Bouchaud"
    }
  ],
  "container-title": "Physical Review X",
  "issued": {
    "date-parts": [
      [
        2011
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
  "URL": "https://doi.org/10.1103/physrevx.1.021006",
  "DOI": "10.1103/physrevx.1.021006"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1103/physrevx.1.021006`, arXiv `1105.1694`, OpenAlex `W1899504783`). Inspected abstract and bibliographic scope (220 characters of registry abstract text; `319` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `04d2e2cb2ffc7b0bf3ed73681c15a0ab575747e25e117256ac3352d281ab48e2`) are staged outside version control under gitignored `literature/downloads/metadata/t-2011-anomalous-price-impact.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `98/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `24/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Toth et al. (2011) universal square-root metaorder price-impact law in latent liquidity. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
