---
title: "Optimal Selfish Mining Strategies in Bitcoin"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "sapirshtein-2015-optimal-selfish-mining"
---
# Optimal Selfish Mining Strategies in Bitcoin

This record registers and evaluates *Optimal Selfish Mining Strategies in Bitcoin* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sapirshtein, A., Sompolinsky, Y., & Zohar, A. (2017). *Optimal Selfish Mining Strategies in Bitcoin*. Financial Cryptography and Data Security (FC 2016). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-662-54970-4_30).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sapirshtein-2015-optimal-selfish-mining",
  "type": "paper-conference",
  "title": "Optimal Selfish Mining Strategies in Bitcoin",
  "author": [
    {
      "given": "Ayelet",
      "family": "Sapirshtein"
    },
    {
      "given": "Yonatan",
      "family": "Sompolinsky"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
    }
  ],
  "container-title": "Financial Cryptography and Data Security (FC 2016)",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.1007/978-3-662-54970-4_30",
  "DOI": "10.1007/978-3-662-54970-4_30"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.1007/978-3-662-54970-4_30`, arXiv `1507.06183`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `598` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). A verified local artifact (`application/pdf`, `385868` bytes, SHA-256 `0cc1fdc04eb5c925e294eff74dc5388f2921b6cd8164985b29dae4cf34da2b34`) and full registry metadata snapshot (SHA-256 `02563c144af61d4e65904f8633c34aa74f3b3b21fac9df2406761dfc38858907`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Sapirshtein, Sompolinsky, & Zohar (FC 2016) Markov decision process characterization of optimal selfish-mining strategies tightening strict profitability thresholds across propagation parameters. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
