---
title: "Adaptive Mixtures of Local Experts"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "jacobs-1991-adaptive-mixtures-local-experts"
---
# Adaptive Mixtures of Local Experts

This record registers and evaluates *Adaptive Mixtures of Local Experts* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Jacobs, R. A., Jordan, M. I., Nowlan, S. J., & Hinton, G. E. (1991). *Adaptive Mixtures of Local Experts*. Neural Computation, *3*(1), 79-87. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1162/neco.1991.3.1.79).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "jacobs-1991-adaptive-mixtures-local-experts",
  "type": "article-journal",
  "title": "Adaptive Mixtures of Local Experts",
  "author": [
    {
      "given": "Robert A.",
      "family": "Jacobs"
    },
    {
      "given": "Michael I.",
      "family": "Jordan"
    },
    {
      "given": "Steven J.",
      "family": "Nowlan"
    },
    {
      "given": "Geoffrey E.",
      "family": "Hinton"
    }
  ],
  "container-title": "Neural Computation",
  "volume": "3",
  "issue": "1",
  "page": "79-87",
  "issued": {
    "date-parts": [
      [
        1991
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        27
      ]
    ]
  },
  "URL": "https://doi.org/10.1162/neco.1991.3.1.79",
  "DOI": "10.1162/neco.1991.3.1.79"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1162/neco.1991.3.1.79`, OpenAlex `W2150884987`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`577` characters of verbatim OpenAlex abstract text; `8464` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `88/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 5, 7, 15 & 19 Gated Model Weighting & Specialist Routers (`#fig-atlas-67`, `#fig-atlas-75`, `#fig-atlas-93`, `#fig-atlas-120`) across **M3, M5**.

Formulates competitive modular learning via a softmax gating network trained jointly with specialized local expert networks under a mixture likelihood objective so individual experts partition distinct input regimes without mutual interference. Specific anchor note: Directly underpins our learned volatility/return model mixers (`#fig-atlas-67`, `#fig-atlas-75`) and the modular split-and-prune specialist routers in Rounds 15 and 19 (`#fig-atlas-93`, `#fig-atlas-120`). Source-specific methodological boundary: Input-conditioned expert routing requires stationary regime boundaries with abundant examples per expert; on scarce financial crisis transitions, gating networks overfit historical regime labels and collapse on the known historical period (`6-coin AUC 0.396` vs `0.505` baseline in Round 15).
