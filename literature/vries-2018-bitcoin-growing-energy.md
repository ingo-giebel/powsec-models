---
title: "Bitcoin's Growing Energy Problem"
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
reference_key: "vries-2018-bitcoin-growing-energy"
---
# Bitcoin's Growing Energy Problem

This record registers and evaluates *Bitcoin's Growing Energy Problem* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

de Vries, A. (2018). *Bitcoin's Growing Energy Problem*. Joule. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.joule.2018.04.016).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "vries-2018-bitcoin-growing-energy",
  "type": "article-journal",
  "title": "Bitcoin's Growing Energy Problem",
  "author": [
    {
      "given": "Alex",
      "family": "de Vries"
    }
  ],
  "container-title": "Joule",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.1016/j.joule.2018.04.016",
  "DOI": "10.1016/j.joule.2018.04.016"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.joule.2018.04.016`, OpenAlex `W2803836845`). Inspected registry bibliographic record, venue classification, and citation metadata (`971` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `c01069e573fd1961e168e9e4a20fc3a63a01bcfb007fc3a5825d8e85d23af097`) are staged outside version control under gitignored `literature/downloads/metadata/vries-2018-bitcoin-growing-energy.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `97/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P03`** (*Miner Balance Sheets, Energy Grid Curtailment, and AI/HPC Reallocation*), supporting **Engine 2 (Heterogeneous miner cohorts, PPA/demand-response, debt revolvers, and AI/HPC pivot)** across **M1 (10-Q/10-K & AI-beta corpus), M2 (Gate M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Grounds cohort-level ASIC efficiency curves, real-options mothballing and hysteresis, power-purchase agreement (PPA) demand-response credits, working-capital revolver covenants, forced treasury BTC sales, and irreversible datacenter capacity reallocation toward AI/HPC workloads. Specific anchor note: de Vries (2018) Joule bottom-up ASIC fleet power-consumption and breakeven methodology. Pillar methodological boundary: Equilibrium free-entry mining models without debt covenants, credit-cliff freezes, or correlated AI equity-factor shocks miss asymmetric balance-sheet capitulation during synchronized tech/crypto drawdowns.
