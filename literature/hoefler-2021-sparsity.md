---
title: "Sparsity in Deep Learning: Pruning and Growth for Efficient Inference and Training in Neural Networks"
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
reference_key: "hoefler-2021-sparsity"
---
# Sparsity in Deep Learning: Pruning and Growth for Efficient Inference and Training in Neural Networks

This record registers and evaluates *Sparsity in Deep Learning: Pruning and Growth for Efficient Inference and Training in Neural Networks* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Hoefler, T., Alistarh, D., Ben-Nun, T., Dryden, N., & Peste, A. (2021). *Sparsity in Deep Learning: Pruning and Growth for Efficient Inference and Training in Neural Networks*. Journal of Machine Learning Research, *22*(241), 1-124. Retrieved December 27, 2026, from [primary source](https://www.jmlr.org/papers/v22/21-0366.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "hoefler-2021-sparsity",
  "type": "article-journal",
  "title": "Sparsity in Deep Learning: Pruning and Growth for Efficient Inference and Training in Neural Networks",
  "author": [
    {
      "given": "Torsten",
      "family": "Hoefler"
    },
    {
      "given": "Dan",
      "family": "Alistarh"
    },
    {
      "given": "Tal",
      "family": "Ben-Nun"
    },
    {
      "given": "Nikoli",
      "family": "Dryden"
    },
    {
      "given": "Alexandra",
      "family": "Peste"
    }
  ],
  "container-title": "Journal of Machine Learning Research",
  "volume": "22",
  "issue": "241",
  "page": "1-124",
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
        27
      ]
    ]
  },
  "URL": "https://www.jmlr.org/papers/v22/21-0366.html"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `JMLR` (`https://www.jmlr.org/papers/v22/21-0366.html`; inspected verbatim JMLR abstract). Added outside the Milestone `M1` PRISMA screening funnel as a curated sparse-rewiring synthesis verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `23/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E and Appendix F Sparsification Survey (`#sec-nn-foundations`, `#sec-coupled-nn-prior-art`) across **M3, M5**.

Synthesizes over 300 studies on sparsification, weight pruning, and dynamic growth for neural network training and inference, including hardware-acceleration mechanisms and parameter-efficiency metrics. Specific anchor note: Upgraded from preprint to published `JMLR 22(241):1-124` (2021) and cited in `#sec-nn-foundations` and `#sec-coupled-nn-prior-art` for dynamic sparse training taxonomy. Source-specific methodological boundary: Surveys computational sparsification in overparameterized high-SNR deep learning rather than low-SNR financial series.
