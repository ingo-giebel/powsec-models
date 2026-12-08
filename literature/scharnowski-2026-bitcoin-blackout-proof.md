---
title: "Bitcoin blackout: Proof-of-work and the risks of mining centralization"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-08"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "scharnowski-2026-bitcoin-blackout-proof"
---
# Bitcoin blackout: Proof-of-work and the risks of mining centralization

This record registers and evaluates *Bitcoin blackout: Proof-of-work and the risks of mining centralization* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Scharnowski, S., & Shi, Y. (2026). *Bitcoin blackout: Proof-of-work and the risks of mining centralization*. Journal of Financial Stability. Retrieved December 7, 2026, from [primary source](https://doi.org/10.2139/ssrn.3936787).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "scharnowski-2026-bitcoin-blackout-proof",
  "type": "article-journal",
  "title": "Bitcoin blackout: Proof-of-work and the risks of mining centralization",
  "author": [
    {
      "given": "Stefan",
      "family": "Scharnowski"
    },
    {
      "given": "Yanghua",
      "family": "Shi"
    }
  ],
  "container-title": "Journal of Financial Stability",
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
  "URL": "https://doi.org/10.2139/ssrn.3936787",
  "DOI": "10.2139/ssrn.3936787"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.2139/ssrn.3936787`, OpenAlex `W7165846251`). Inspected abstract and bibliographic scope (762 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`text/html`, `2684` bytes, SHA-256 `96df01d7033d7b6378e3765cb437091c009758950097c10adbc3696a2806bf2f`) and full registry metadata snapshot (SHA-256 `901aedd681084f17e6b1c64c601408f80b310d6dde0b80dfc9593d29eed1c171`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: Journal of Financial Stability; the registry DOI `10.2139/ssrn.3936787` identifies the open SSRN edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `81/100`: methodological rigor `21/25`, coupled-model relevance `20/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P03`** (*Miner Balance Sheets, Energy Grid Curtailment, and AI/HPC Reallocation*), supporting **Engine 2 (Heterogeneous miner cohorts, PPA/demand-response, debt revolvers, and AI/HPC pivot)** across **M1 (10-Q/10-K & AI-beta corpus), M2 (Gate M2.3), M3**.

Grounds cohort-level ASIC efficiency curves, real-options mothballing and hysteresis, power-purchase agreement (PPA) demand-response credits, working-capital revolver covenants, forced treasury BTC sales, and irreversible datacenter capacity reallocation toward AI/HPC workloads. Specific anchor note: Scharnowski & Shi (2021, SSRN 3936787) empirical natural-experiment study of the April 2021 regional grid blackout, abrupt PoW hashrate drop, block-interval dilation, and mining centralization. Methodological boundary: Equilibrium free-entry mining models without debt covenants, credit-cliff freezes, or correlated AI equity-factor shocks miss asymmetric balance-sheet capitulation during synchronized tech/crypto drawdowns.
