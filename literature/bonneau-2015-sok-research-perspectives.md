---
title: "SoK: Research Perspectives and Challenges for Bitcoin and Cryptocurrencies"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "bonneau-2015-sok-research-perspectives"
---
# SoK: Research Perspectives and Challenges for Bitcoin and Cryptocurrencies

This record registers and evaluates *SoK: Research Perspectives and Challenges for Bitcoin and Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bonneau, J., Miller, A. E., Clark, J., Narayanan, A., Kroll, J. A., & Felten, E. W. (2015). *SoK: Research Perspectives and Challenges for Bitcoin and Cryptocurrencies*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2015.14).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bonneau-2015-sok-research-perspectives",
  "type": "paper-conference",
  "title": "SoK: Research Perspectives and Challenges for Bitcoin and Cryptocurrencies",
  "author": [
    {
      "given": "Joseph",
      "family": "Bonneau"
    },
    {
      "given": "Andrew E.",
      "family": "Miller"
    },
    {
      "given": "Jeremy",
      "family": "Clark"
    },
    {
      "given": "Arvind",
      "family": "Narayanan"
    },
    {
      "given": "Joshua A.",
      "family": "Kroll"
    },
    {
      "given": "Edward W.",
      "family": "Felten"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
  "issued": {
    "date-parts": [
      [
        2015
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
  "URL": "https://doi.org/10.1109/sp.2015.14",
  "DOI": "10.1109/sp.2015.14"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2015.14`, OpenAlex `W1907293129`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1626` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `272334` bytes, SHA-256 `995eea5e23047e9a4082ffe150f008104aa465bd11f3de135c19557fdbe56219`) and full registry metadata snapshot (SHA-256 `01e8934680b9ae5d1c9c1c4b027fd4e216d71c287680fa5fad344328121a0661`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `99/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Bonneau et al. S&P'15 SoK research perspectives and systemic challenges for Bitcoin. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
