---
title: "SoK: Algorithmic Incentive Manipulation Attacks on Permissionless PoW Cryptocurrencies"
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
reference_key: "judmayer-2021-sok-algorithmic-incentive"
---
# SoK: Algorithmic Incentive Manipulation Attacks on Permissionless PoW Cryptocurrencies

This record registers and evaluates *SoK: Algorithmic Incentive Manipulation Attacks on Permissionless PoW Cryptocurrencies* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Judmayer, A., Stifter, N., Zamyatin, A., Tsabary, I., Eyal, I., Gaži, P., Meiklejohn, S., & Weippl, E. R. (2021). *SoK: Algorithmic Incentive Manipulation Attacks on Permissionless PoW Cryptocurrencies*. Lecture notes in computer science. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-3-662-63958-0_38).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "judmayer-2021-sok-algorithmic-incentive",
  "type": "paper-conference",
  "title": "SoK: Algorithmic Incentive Manipulation Attacks on Permissionless PoW Cryptocurrencies",
  "author": [
    {
      "given": "Aljosha",
      "family": "Judmayer"
    },
    {
      "given": "Nicholas",
      "family": "Stifter"
    },
    {
      "given": "Alexei",
      "family": "Zamyatin"
    },
    {
      "given": "Itay",
      "family": "Tsabary"
    },
    {
      "given": "Ittay",
      "family": "Eyal"
    },
    {
      "given": "Peter",
      "family": "Ga\u017ei"
    },
    {
      "given": "Sarah",
      "family": "Meiklejohn"
    },
    {
      "given": "Edgar R.",
      "family": "Weippl"
    }
  ],
  "container-title": "Lecture notes in computer science",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.1007/978-3-662-63958-0_38",
  "DOI": "10.1007/978-3-662-63958-0_38"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-3-662-63958-0_38`, OpenAlex `W3127359013`). Inspected registry bibliographic record, venue classification, and citation metadata (`23` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `fbd413fd6540de0da210dd9592db16e81fa734f79abc00cb6a190efc1da75f0e`) are staged outside version control under gitignored `literature/downloads/metadata/judmayer-2021-sok-algorithmic-incentive.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Judmayer et al. FC'21 SoK on PoW bribery, out-of-band incentives, and consensus manipulation. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
