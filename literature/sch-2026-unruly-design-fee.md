---
title: "Unruly by Design: Fee Volatility and Strategic Attacks in Bitcoin Mining"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sch-2026-unruly-design-fee"
---
# Unruly by Design: Fee Volatility and Strategic Attacks in Bitcoin Mining

This record registers and evaluates *Unruly by Design: Fee Volatility and Strategic Attacks in Bitcoin Mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Schär, F., Thürkauf, D., & Yermack, D. (2026). *Unruly by Design: Fee Volatility and Strategic Attacks in Bitcoin Mining*. National Bureau of Economic Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3386/w35443).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sch-2026-unruly-design-fee",
  "type": "report",
  "title": "Unruly by Design: Fee Volatility and Strategic Attacks in Bitcoin Mining",
  "author": [
    {
      "given": "Fabian",
      "family": "Sch\u00e4r"
    },
    {
      "given": "Dario",
      "family": "Th\u00fcrkauf"
    },
    {
      "given": "David",
      "family": "Yermack"
    }
  ],
  "container-title": "National Bureau of Economic Research",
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
  "URL": "https://doi.org/10.3386/w35443",
  "DOI": "10.3386/w35443"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3386/w35443`, OpenAlex `W7168205655`). Inspected abstract and bibliographic scope (673 characters of registry abstract text; `0` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2661676` bytes, SHA-256 `53da97ff4c2cd6f556b036c376fa588850d1855584cc6f50a91b8f76bea555ca`) and full registry metadata snapshot (SHA-256 `803e468d233e03f11be84b3eae569e2dea8a714ec32dcffc28586fa66d3e133b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `78/100`: methodological rigor `15/25`, coupled-model relevance `14/25`, citation authority `8/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Schar, Thurkauf, & Yermack (2026, NBER w35443) frontier theoretical and empirical analysis of post-halving transaction-fee volatility and strategic block-withholding / undercutting incentives. Methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
