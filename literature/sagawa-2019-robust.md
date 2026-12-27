---
title: "Distributionally Robust Neural Networks for Group Shifts: On the Importance of Regularization for Worst-Case Generalization"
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
reference_key: "sagawa-2019-robust"
---
# Distributionally Robust Neural Networks for Group Shifts: On the Importance of Regularization for Worst-Case Generalization

This record registers and evaluates *Distributionally Robust Neural Networks for Group Shifts: On the Importance of Regularization for Worst-Case Generalization* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sagawa, S., Koh, P. W., Hashimoto, T. B., & Liang, P. (2020). *Distributionally Robust Neural Networks for Group Shifts: On the Importance of Regularization for Worst-Case Generalization*. International Conference on Learning Representations (ICLR). Retrieved December 27, 2026, from [primary source](https://openreview.net/forum?id=ryxGuJrFvS).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sagawa-2019-robust",
  "type": "paper-conference",
  "title": "Distributionally Robust Neural Networks for Group Shifts: On the Importance of Regularization for Worst-Case Generalization",
  "author": [
    {
      "given": "Shiori",
      "family": "Sagawa"
    },
    {
      "given": "Pang Wei",
      "family": "Koh"
    },
    {
      "given": "Tatsunori B.",
      "family": "Hashimoto"
    },
    {
      "given": "Percy",
      "family": "Liang"
    }
  ],
  "container-title": "International Conference on Learning Representations",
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
  "URL": "https://openreview.net/forum?id=ryxGuJrFvS"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `ICLR 2020 / OpenReview` (`https://openreview.net/forum?id=ryxGuJrFvS`). Added outside the Milestone `M1` PRISMA screening funnel as a curated robustness citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `20/25`, citation authority `24/25`, openness and reproducibility `22/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Group-Shift Robustness Comparison in Neural Studies across **M3, M5**.

Introduces stochastic group distributionally robust optimization (`Group DRO`) for neural networks and demonstrates that strong regularization is required to prevent overparameterized models from memorizing spurious correlations and degrading worst-group generalization. Specific anchor note: Upgraded from arXiv preprint to published ICLR 2020 edition (`openreview.net/forum?id=ryxGuJrFvS`) to align `paper/references.bib` with peer-reviewed conference provenance. Source-specific methodological boundary: Assumes pre-defined discrete training groups with stable group-conditional distributions rather than unknown future financial market regimes.
