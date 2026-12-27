---
title: "Portfolio choice with small temporary and transient price impact"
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
reference_key: "ekren-2019-portfolio-choice-small"
---
# Portfolio choice with small temporary and transient price impact

This record registers and evaluates *Portfolio choice with small temporary and transient price impact* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ekren, I., & Muhle‐Karbe, J. (2019). *Portfolio choice with small temporary and transient price impact*. Mathematical Finance. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1111/mafi.12204).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ekren-2019-portfolio-choice-small",
  "type": "article-journal",
  "title": "Portfolio choice with small temporary and transient price impact",
  "author": [
    {
      "given": "Ibrahim",
      "family": "Ekren"
    },
    {
      "given": "Johannes",
      "family": "Muhle\u2010Karbe"
    }
  ],
  "container-title": "Mathematical Finance",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1111/mafi.12204",
  "DOI": "10.1111/mafi.12204"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1111/mafi.12204`, arXiv `1705.00672`, OpenAlex `W2610699589`). Inspected abstract and bibliographic scope (634 characters of registry abstract text; `32` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `596852` bytes, SHA-256 `c318f988bbf839ab0064ab8d516a75866ad088768e6b783466222cba9abb7b5f`) and full registry metadata snapshot (SHA-256 `22e6948c415da74ef0812afb0416aa87c905cb51c56c38208f840882e02eb113`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
