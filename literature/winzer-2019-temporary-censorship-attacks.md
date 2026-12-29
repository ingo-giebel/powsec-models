---
title: "Temporary Censorship Attacks in the Presence of Rational Miners"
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
reference_key: "winzer-2019-temporary-censorship-attacks"
---
# Temporary Censorship Attacks in the Presence of Rational Miners

This record registers and evaluates *Temporary Censorship Attacks in the Presence of Rational Miners* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Winzer, F., Herd, B., & Faust, S. (2019). *Temporary Censorship Attacks in the Presence of Rational Miners*. IEEE European Symposium on Security and Privacy Workshops (EuroS&PW). Retrieved December 7, 2026, from [primary source](https://doi.org/10.1109/eurospw.2019.00046).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "winzer-2019-temporary-censorship-attacks",
  "type": "paper-conference",
  "title": "Temporary Censorship Attacks in the Presence of Rational Miners",
  "author": [
    {
      "given": "Fredrik",
      "family": "Winzer"
    },
    {
      "given": "Benjamin",
      "family": "Herd"
    },
    {
      "given": "Sebastian",
      "family": "Faust"
    }
  ],
  "container-title": "IEEE European Symposium on Security and Privacy Workshops (EuroS&PW)",
  "issued": {
    "date-parts": [
      [
        2019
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
  "URL": "https://doi.org/10.1109/eurospw.2019.00046",
  "DOI": "10.1109/eurospw.2019.00046"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1109/eurospw.2019.00046`, OpenAlex `W2966415822`). Inspected abstract and bibliographic scope (1011 characters of registry abstract text; `66` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `830fa7e99c8d5152d5af489458dfbabab43e4b07a8a132fac212013df0ecfaa3`) are staged outside version control under gitignored `literature/downloads/metadata/winzer-2019-temporary-censorship-attacks.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Winzer-Herd-Faust EuroS&PW'19 temporary censorship bribery attacks. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
