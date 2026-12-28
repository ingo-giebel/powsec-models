---
title: "Taxonomy of centralization in public blockchain systems: A systematic literature review"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "sai-2021-taxonomy-centralization-public"
---
# Taxonomy of centralization in public blockchain systems: A systematic literature review

This record registers and evaluates *Taxonomy of centralization in public blockchain systems: A systematic literature review* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sai, A. R., Buckley, J., Fitzgerald, B. F., & Le Gear, A. (2021). *Taxonomy of centralization in public blockchain systems: A systematic literature review*. Information Processing & Management. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1016/j.ipm.2021.102584).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sai-2021-taxonomy-centralization-public",
  "type": "article-journal",
  "title": "Taxonomy of centralization in public blockchain systems: A systematic literature review",
  "author": [
    {
      "given": "Ashish Rajendra",
      "family": "Sai"
    },
    {
      "given": "Jim",
      "family": "Buckley"
    },
    {
      "given": "Brian F.",
      "family": "Fitzgerald"
    },
    {
      "given": "Andrew",
      "family": "Le Gear"
    }
  ],
  "container-title": "Information Processing & Management",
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
  "URL": "https://doi.org/10.1016/j.ipm.2021.102584",
  "DOI": "10.1016/j.ipm.2021.102584"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1016/j.ipm.2021.102584`, arXiv `2009.12542`, OpenAlex `W3087807162`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `193` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `9be9baf1c1c29988fe81f5c296bad4ce981f09feafe81daeace92df33cc5fa88`) are staged outside version control under gitignored `literature/downloads/metadata/sai-2021-taxonomy-centralization-public.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `83/100`: methodological rigor `21/25`, coupled-model relevance `16/25`, citation authority `21/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P02`** (*Adversarial Mining, Pool Centralization, and Soft-Fork Governance*), supporting **Engine 3 (Entity-adjusted mining-pool concentration, Stratum V2, and BIP signaling)** across **M1, M2 (Gate M2.2), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Quantifies incentive-compatibility thresholds under selfish/stubborn mining, bribery, feather-forking, network-layer eclipse/routing delays, entity-consolidated pool Herfindahl-Hirschman Index (HHI) exposure, Stratum V2 Job Declaration template dispersion, and contentious soft-fork signaling. Pillar methodological boundary: Single-game Markov decision process thresholds typically hold exchange rates, fee backlogs, and pool operator balance-sheet distress fixed, requiring explicit coupling to Engines 2, 4, and 5.
