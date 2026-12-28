---
title: "Pretrained Time-Series Foundation Models for Financial Return Forecasting"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "noguer-2026-pretrained-foundation-models"
---
# Pretrained Time-Series Foundation Models for Financial Return Forecasting

This record registers and evaluates *Pretrained Time-Series Foundation Models for Financial Return Forecasting* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Noguer I Alonso, M., & Pereira Franklin, R. (2026). *Pretrained Time-Series Foundation Models for Financial Return Forecasting*. arXiv. Retrieved December 27, 2026, from [primary source](https://arxiv.org/abs/2606.27100).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "noguer-2026-pretrained-foundation-models",
  "type": "report",
  "title": "Pretrained Time-Series Foundation Models for Financial Return Forecasting",
  "author": [
    {
      "given": "Miquel",
      "family": "Noguer I Alonso"
    },
    {
      "given": "Rodolfo",
      "family": "Pereira Franklin"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2606.27100",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://arxiv.org/abs/2606.27100",
  "DOI": "10.48550/arxiv.2606.27100"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.2606.27100`, arXiv `2606.27100`, OpenAlex `W7166168876`; inspected verbatim OpenAlex abstract; `14` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated forecasting citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `80/100`: methodological rigor `18/25`, coupled-model relevance `23/25`, citation authority `17/25`, openness and reproducibility `22/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Better Models and Appendix E Time-Series Foundation Model Comparison (`#sec-better-models`, `#sec-nn-foundations`) across **M3, M5**.

Benchmarks pretrained time-series foundation models (`TimeGPT`, `TimesFM-2.5`, `Moirai-2.0`, `Chronos`, `Chronos-2`) against train-from-scratch neural baselines (`NBEATS`, `NHITS`, `PatchTST`, `iTransformer`, `KAN`) and random walks on five liquid US equities (`AAPL`, `AMZN`, `GOOG`, `JPM`, `META`) under rolling-origin evaluation. Specific anchor note: Cited in `#sec-better-models` and `#sec-nn-foundations` for finding that large pretrained models ranked first in most settings while reliably beating random-walk forecasts in only two cases; the study tested neither `DLinear` nor Ridge regression. Source-specific methodological boundary: Preprint evaluated on five US equities whose historical dates may overlap foundation-model pretraining corpora.
