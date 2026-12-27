---
title: "Diversification across mining pools: optimal mining strategies under PoW"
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
reference_key: "chatzigiannis-2022-diversification-across"
---
# Diversification across mining pools: optimal mining strategies under PoW

This record registers and evaluates *Diversification across mining pools: optimal mining strategies under PoW* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chatzigiannis, P., Baldimtsi, F., Griva, I., & Li, J. (2022). *Diversification across mining pools: optimal mining strategies under PoW*. Journal of Cybersecurity. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/cybsec/tyab027).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chatzigiannis-2022-diversification-across",
  "type": "article-journal",
  "title": "Diversification across mining pools: optimal mining strategies under PoW",
  "author": [
    {
      "given": "Panagiotis",
      "family": "Chatzigiannis"
    },
    {
      "given": "Foteini",
      "family": "Baldimtsi"
    },
    {
      "given": "Igor",
      "family": "Griva"
    },
    {
      "given": "Jiasun",
      "family": "Li"
    }
  ],
  "container-title": "Journal of Cybersecurity",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.1093/cybsec/tyab027",
  "DOI": "10.1093/cybsec/tyab027"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/cybsec/tyab027`, arXiv `1905.04624`, OpenAlex `W2944490618`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `35` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `f5a5424906c304e81b3555f14faece3f0bde82e6759d2c3c5445a75fde64c354`) are staged outside version control under gitignored `literature/downloads/metadata/chatzigiannis-2022-diversification-across.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `21/25`, coupled-model relevance `18/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
