---
title: "DeFi Lending: Returns, Leverage, and Liquidation Risk"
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
reference_key: "chiu-2026-defi-lending-returns"
---
# DeFi Lending: Returns, Leverage, and Liquidation Risk

This record registers and evaluates *DeFi Lending: Returns, Leverage, and Liquidation Risk* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chiu, J., & Danışman, F. B. (2026). *DeFi Lending: Returns, Leverage, and Liquidation Risk*. Bank of Canada Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.34989/sap-2026-13).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chiu-2026-defi-lending-returns",
  "type": "article-journal",
  "title": "DeFi Lending: Returns, Leverage, and Liquidation Risk",
  "author": [
    {
      "given": "Jonathan",
      "family": "Chiu"
    },
    {
      "given": "Furkan Berk",
      "family": "Dan\u0131\u015fman"
    }
  ],
  "container-title": "Bank of Canada Research",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.34989/sap-2026-13",
  "DOI": "10.34989/sap-2026-13"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.34989/sap-2026-13`, OpenAlex `W7148353716`). Inspected abstract and bibliographic scope (654 characters of registry abstract text; `4` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1429318` bytes, SHA-256 `27ba23840d6f0e6b2a992155de4207e01e893def56ada6a98b01aa7e4f126a03`) and full registry metadata snapshot (SHA-256 `fa44dc1a71beb3a97fd1724bf68038616304fb3feb3c0bd89a5c367f51b07b8a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
