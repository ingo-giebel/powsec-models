---
title: "Constrained liquidity provision in currency markets"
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
reference_key: "huang-2025-constrained-liquidity-provision"
---
# Constrained liquidity provision in currency markets

This record registers and evaluates *Constrained liquidity provision in currency markets* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Huang, W., Ranaldo, A., Schrimpf, A., & Somogyi, F. (2025). *Constrained liquidity provision in currency markets*. Journal of Financial Economics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.jfineco.2025.104028).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "huang-2025-constrained-liquidity-provision",
  "type": "article-journal",
  "title": "Constrained liquidity provision in currency markets",
  "author": [
    {
      "given": "Wenqian",
      "family": "Huang"
    },
    {
      "given": "Angelo",
      "family": "Ranaldo"
    },
    {
      "given": "Andreas",
      "family": "Schrimpf"
    },
    {
      "given": "Fabricius",
      "family": "Somogyi"
    }
  ],
  "container-title": "Journal of Financial Economics",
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
  "URL": "https://doi.org/10.1016/j.jfineco.2025.104028",
  "DOI": "10.1016/j.jfineco.2025.104028"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.jfineco.2025.104028`, OpenAlex `W4407898794`). Inspected abstract and bibliographic scope (792 characters of registry abstract text; `29` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5751160d613e7472f4c4496b55f19a8520de7dba77b330e81295f8ab2e48f377`) are staged outside version control under gitignored `literature/downloads/metadata/huang-2025-constrained-liquidity-provision.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `18/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
