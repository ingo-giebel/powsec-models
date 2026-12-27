---
title: "Predicting systemic financial crises with recurrent neural networks"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "tolo-2020-crises-recurrent"
---
# Predicting systemic financial crises with recurrent neural networks

This record registers and evaluates *Predicting systemic financial crises with recurrent neural networks* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Tölö, E. (2020). *Predicting systemic financial crises with recurrent neural networks*. Journal of Financial Stability, *49*, 100746. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1016/j.jfs.2020.100746).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "tolo-2020-crises-recurrent",
  "type": "article-journal",
  "title": "Predicting systemic financial crises with recurrent neural networks",
  "author": [
    {
      "given": "Eero",
      "family": "Tölö"
    }
  ],
  "container-title": "Journal of Financial Stability",
  "volume": "49",
  "page": "100746",
  "issued": {
    "date-parts": [
      [
        2020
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
  "URL": "https://doi.org/10.1016/j.jfs.2020.100746",
  "DOI": "10.1016/j.jfs.2020.100746"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1016/j.jfs.2020.100746`, OpenAlex `W2970527275`; `129` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated recurrent-crisis-forecasting verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `85/100`: methodological rigor `23/25`, coupled-model relevance `22/25`, citation authority `21/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E Gated Recurrent Early-Warning Literature (`#sec-nn-foundations`) across **M3, M5**.

Investigates `LSTM` and `GRU` recurrent neural networks for predicting systemic banking crises on multi-country annual macro-financial panel data relative to logistic early-warning benchmarks. Specific anchor note: Cited in `#sec-nn-foundations` as an empirical research study of gated recurrence on systemic-banking-crisis panels rather than evidence of operational production deployment. Source-specific methodological boundary: Operates on low-frequency multi-country macroeconomic panels rather than high-frequency single-asset daily market timing.
