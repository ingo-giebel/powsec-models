---
title: "Alpha Go Everywhere: Machine Learning and International Stock Returns"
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
reference_key: "choi-2025-alpha-go-everywhere"
---
# Alpha Go Everywhere: Machine Learning and International Stock Returns

This record registers and evaluates *Alpha Go Everywhere: Machine Learning and International Stock Returns* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Choi, D., Jiang, W., & Zhang, C. (2025). *Alpha Go Everywhere: Machine Learning and International Stock Returns*. The Review of Asset Pricing Studies, *15*(3-4), 288-331. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1093/rapstu/raaf005).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "choi-2025-alpha-go-everywhere",
  "type": "article-journal",
  "title": "Alpha Go Everywhere: Machine Learning and International Stock Returns",
  "author": [
    {
      "given": "Darwin",
      "family": "Choi"
    },
    {
      "given": "Wenxi",
      "family": "Jiang"
    },
    {
      "given": "Chao",
      "family": "Zhang"
    }
  ],
  "container-title": "The Review of Asset Pricing Studies",
  "volume": "15",
  "issue": "3-4",
  "page": "288-331",
  "issued": {
    "date-parts": [
      [
        2025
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
  "URL": "https://doi.org/10.1093/rapstu/raaf005",
  "DOI": "10.1093/rapstu/raaf005"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1093/rapstu/raaf005`, OpenAlex `W4411759193`; inspected verbatim OpenAlex abstract; `34` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated cross-market transfer citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `86/100`: methodological rigor `24/25`, coupled-model relevance `22/25`, citation authority `20/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Cross-Market Learning Comparison (`#sec-better-models`) across **M3, M5**.

Applies machine learning to cross-sectional international stock return prediction using firm characteristics, finding that neural networks trained separately in each market outperform a transfer model trained with US data alone, while incorporating variables constructed from US firm characteristics enhances local predictability. Specific anchor note: Cited in `#sec-better-models` explicitly for the contrast between market-specific models and a US-trained transfer model rather than a globally pooled multi-country model. Source-specific methodological boundary: Evaluates cross-sectional monthly stock rankings from firm characteristics rather than daily index-level crash timing.
