---
title: "Execution-Aware Filtering of Bellman-Ford Cryptocurrency Arbitrage Candidates Using a Financial-Feature-Augmented Temporal Graph Neural Network"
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
reference_key: "moon-2026-execution-aware-filtering"
---
# Execution-Aware Filtering of Bellman-Ford Cryptocurrency Arbitrage Candidates Using a Financial-Feature-Augmented Temporal Graph Neural Network

This record registers and evaluates *Execution-Aware Filtering of Bellman-Ford Cryptocurrency Arbitrage Candidates Using a Financial-Feature-Augmented Temporal Graph Neural Network* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Moon, K., & Lee, Z. (2026). *Execution-Aware Filtering of Bellman-Ford Cryptocurrency Arbitrage Candidates Using a Financial-Feature-Augmented Temporal Graph Neural Network*. IEEE Access. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/access.2026.3753743).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "moon-2026-execution-aware-filtering",
  "type": "article-journal",
  "title": "Execution-Aware Filtering of Bellman-Ford Cryptocurrency Arbitrage Candidates Using a Financial-Feature-Augmented Temporal Graph Neural Network",
  "author": [
    {
      "given": "Kunwoong",
      "family": "Moon"
    },
    {
      "given": "Zoonky",
      "family": "Lee"
    }
  ],
  "container-title": "IEEE Access",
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
  "URL": "https://doi.org/10.1109/access.2026.3753743",
  "DOI": "10.1109/access.2026.3753743"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/access.2026.3753743`, OpenAlex `W7226010382`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1466082` bytes, SHA-256 `7eba84154fa5d107fdd52e7053bb0fc22d5473b4863e891f1c8d6d9d00619cd5`) and full registry metadata snapshot (SHA-256 `fc1e2abd1d1285c3812ea0a4604a1165b381758588de6da5d2ad6c8dee396293`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
