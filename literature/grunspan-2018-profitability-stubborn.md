---
title: "On profitability of stubborn mining"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-08"
reference_key: "grunspan-2018-profitability-stubborn"
---
# On profitability of stubborn mining

This record registers and evaluates *On profitability of stubborn mining* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Grunspan, C., & Pérez-Marco, R. (2018). *On profitability of stubborn mining*. arXiv. Retrieved December 7, 2026, from [primary source](https://arxiv.org/abs/1808.01041), DOI [10.48550/arxiv.1808.01041](https://doi.org/10.48550/arxiv.1808.01041).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "grunspan-2018-profitability-stubborn",
  "type": "report",
  "title": "On profitability of stubborn mining",
  "author": [
    {
      "given": "Cyril",
      "family": "Grunspan"
    },
    {
      "given": "Ricardo",
      "family": "P\u00e9rez-Marco"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1808.01041",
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
  "URL": "https://arxiv.org/abs/1808.01041",
  "DOI": "10.48550/arxiv.1808.01041"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `arXiv` (DOI `10.48550/arxiv.1808.01041`, arXiv `1808.01041`). Inspected abstract and bibliographic scope (613 characters of registry abstract text; `21` recorded scholarly citations at verification per the OpenAlex citation index on `2026-12-08`). Authoritative bibliographic metadata and abstract provenance (SHA-256 `ddde6d88a15975df302fea070074561e669f41a4068f62b08152035c6e12866d`) are staged outside version control under gitignored `literature/downloads/metadata/grunspan-2018-profitability-stubborn.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `21/25`, coupled-model relevance `25/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Specific anchor note: Grunspan & Perez-Marco (2018) exact martingale profitability analysis of stubborn mining. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
