---
title: "Hijacking Bitcoin: Routing Attacks on Cryptocurrencies"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "apostolaki-2017-hijacking-bitcoin-routing"
---
# Hijacking Bitcoin: Routing Attacks on Cryptocurrencies

This record registers and evaluates *Hijacking Bitcoin: Routing Attacks on Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Apostolaki, M., Zohar, A., & Vanbever, L. (2017). *Hijacking Bitcoin: Routing Attacks on Cryptocurrencies*. IEEE Symposium on Security and Privacy (S&P). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/sp.2017.29).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "apostolaki-2017-hijacking-bitcoin-routing",
  "type": "paper-conference",
  "title": "Hijacking Bitcoin: Routing Attacks on Cryptocurrencies",
  "author": [
    {
      "given": "Maria",
      "family": "Apostolaki"
    },
    {
      "given": "Aviv",
      "family": "Zohar"
    },
    {
      "given": "Laurent",
      "family": "Vanbever"
    }
  ],
  "container-title": "IEEE Symposium on Security and Privacy (S&P)",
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
  "URL": "https://doi.org/10.1109/sp.2017.29",
  "DOI": "10.1109/sp.2017.29"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/sp.2017.29`, OpenAlex `W2611050176`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `548` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `24185c80a39af5213f24724660d90bf7d809d71bc2949a2a9c2cf1a9d3a03f4b`) are staged outside version control under gitignored `literature/downloads/metadata/apostolaki-2017-hijacking-bitcoin-routing.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Apostolaki-Zohar-Vanbever (2017) BGP routing hijacks partitioning Bitcoin mining power. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
