---
title: "Machine Learning Analytics for Blockchain-Based Financial Markets: A Confidence-Threshold Framework for Cryptocurrency Price Direction Prediction"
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
reference_key: "kuznetsov-2025-machine-learning-analytics"
---
# Machine Learning Analytics for Blockchain-Based Financial Markets: A Confidence-Threshold Framework for Cryptocurrency Price Direction Prediction

This record registers and evaluates *Machine Learning Analytics for Blockchain-Based Financial Markets: A Confidence-Threshold Framework for Cryptocurrency Price Direction Prediction* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kuznetsov, O., Kostenko, O. V., Klymenko, K. O., Hbur, Z. V., & Kovalskyi, R. (2025). *Machine Learning Analytics for Blockchain-Based Financial Markets: A Confidence-Threshold Framework for Cryptocurrency Price Direction Prediction*. Applied Sciences. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/app152011145).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kuznetsov-2025-machine-learning-analytics",
  "type": "article-journal",
  "title": "Machine Learning Analytics for Blockchain-Based Financial Markets: A Confidence-Threshold Framework for Cryptocurrency Price Direction Prediction",
  "author": [
    {
      "given": "Oleksandr",
      "family": "Kuznetsov"
    },
    {
      "given": "Oleksii V.",
      "family": "Kostenko"
    },
    {
      "given": "K.O.",
      "family": "Klymenko"
    },
    {
      "given": "Zoriana V.",
      "family": "Hbur"
    },
    {
      "given": "Roman",
      "family": "Kovalskyi"
    }
  ],
  "container-title": "Applied Sciences",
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
  "URL": "https://doi.org/10.3390/app152011145",
  "DOI": "10.3390/app152011145"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/app152011145`, OpenAlex `W4415282547`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `22d9611964b0366e37317086333f7d241c73fdb5e583fd9cffd3c9b03bd07ccb`) are staged outside version control under gitignored `literature/downloads/metadata/kuznetsov-2025-machine-learning-analytics.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P06`** (*Market Microstructure, Order-Book Resilience, and Fire-Sale Liquidation Cascades*), supporting **Engine 5a (Transient/permanent market impact, resilience decay, and OTC buffer depletion)** across **M1, M2 (Gate M2.3), M3, M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Parameterizes linear permanent and nonlinear/transient order-book price impact, exponentially replenishing market depth, funding-to-market liquidity spirals, and endogenous distressed-selling feedback across fragmented spot and derivative venues. Pillar methodological boundary: Empirical impact coefficients calibrated in tranquil equity or FX regimes underestimate depth evaporation during 24/7 weekend crypto deleveraging unless coupled to state-dependent resilience decay.
