---
title: "Market Structure in Bitcoin Mining"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "ma-2018-market-structure-bitcoin"
---
# Market Structure in Bitcoin Mining

This record registers and evaluates *Market Structure in Bitcoin Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ma, J., Gans, J., & Tourky, R. (2018). *Market Structure in Bitcoin Mining*. National Bureau of Economic Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3386/w24242).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ma-2018-market-structure-bitcoin",
  "type": "report",
  "title": "Market Structure in Bitcoin Mining",
  "author": [
    {
      "given": "June",
      "family": "Ma"
    },
    {
      "given": "Joshua",
      "family": "Gans"
    },
    {
      "given": "Rabee",
      "family": "Tourky"
    }
  ],
  "container-title": "National Bureau of Economic Research",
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
  "URL": "https://doi.org/10.3386/w24242",
  "DOI": "10.3386/w24242"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3386/w24242`, OpenAlex `W2787016287`). Inspected abstract and bibliographic scope (841 characters of registry abstract text; `81` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `395295` bytes, SHA-256 `96c32f849e72668bf7f74804bad1ff306e79b179908cc50010dfcb442d9990b3`) and full registry metadata snapshot (SHA-256 `1c38837cc40c22ee12afec5e52ea8ccaa17ffcb6eff1657e9284fd2bc05d0cf7`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `15/25`, coupled-model relevance `25/25`, citation authority `17/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P03`** (*Miner Balance Sheets, Energy Grid Curtailment, and AI/HPC Reallocation*), supporting **Engine 2 (Heterogeneous miner cohorts, PPA/demand-response, debt revolvers, and AI/HPC pivot)** across **M1 (10-Q/10-K & AI-beta corpus), M2 (Gate M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Grounds cohort-level ASIC efficiency curves, real-options mothballing and hysteresis, power-purchase agreement (PPA) demand-response credits, working-capital revolver covenants, forced treasury BTC sales, and irreversible datacenter capacity reallocation toward AI/HPC workloads. Specific anchor note: Ma, Gans, & Tourky (2018, NBER w24242) free-entry patent-race / Cournot equilibrium model of Bitcoin PoW mining investment and resource dissipation. Pillar methodological boundary: Equilibrium free-entry mining models without debt covenants, credit-cliff freezes, or correlated AI equity-factor shocks miss asymmetric balance-sheet capitulation during synchronized tech/crypto drawdowns.
