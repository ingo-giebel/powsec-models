---
title: "A Million Metaorder Analysis of Market Impact on the Bitcoin"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "donier-2015-million-metaorder-market-impact"
---
# A Million Metaorder Analysis of Market Impact on the Bitcoin

This record registers and evaluates *A Million Metaorder Analysis of Market Impact on the Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Donier, J., & Bonart, J. (2015). *A Million Metaorder Analysis of Market Impact on the Bitcoin*. Market Microstructure and Liquidity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1142/S2382626615500082).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "donier-2015-million-metaorder-market-impact",
  "type": "article-journal",
  "title": "A Million Metaorder Analysis of Market Impact on the Bitcoin",
  "author": [
    {
      "given": "Jonathan",
      "family": "Donier"
    },
    {
      "given": "Julius",
      "family": "Bonart"
    }
  ],
  "container-title": "Market Microstructure and Liquidity",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1142/S2382626615500082",
  "DOI": "10.1142/s2382626615500082"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1142/s2382626615500082`, arXiv `1412.4503`, OpenAlex `W2953233525`). Inspected bibliographic metadata, project screening scope, and staged local artifact (no verbatim registry abstract returned by OpenAlex; `89` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `1255803` bytes, SHA-256 `ce3cbceeed52c08f760c688dc00710807c23fef6b2e3ec1d79bcbdf4ec4f7c8a`) and full registry metadata snapshot (SHA-256 `63d20bfeb74597f37beb100aa33a209125d2233736ea125baf7b9f42f0124320`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `19/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Specific anchor note: Direct empirical square-root metaorder impact analysis on Bitcoin order flow; directly relevant to BTC execution modeling while bounded by historical single-venue (Mt. Gox) market structure vs. modern fragmented liquidity. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
