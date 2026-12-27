---
title: "Rigging the Lottery: Making All Tickets Winners"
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
reference_key: "evci-2020-rigging-lottery"
---
# Rigging the Lottery: Making All Tickets Winners

This record registers and evaluates *Rigging the Lottery: Making All Tickets Winners* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Evci, U., Gale, T., Menick, J., Castro, P. S., & Elsen, E. (2020). *Rigging the Lottery: Making All Tickets Winners*. Proceedings of the 37th International Conference on Machine Learning (PMLR), *119*, 2943-2952. Retrieved December 27, 2026, from [primary source](https://proceedings.mlr.press/v119/evci20a.html).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "evci-2020-rigging-lottery",
  "type": "paper-conference",
  "title": "Rigging the Lottery: Making All Tickets Winners",
  "author": [
    {
      "given": "Utku",
      "family": "Evci"
    },
    {
      "given": "Trevor",
      "family": "Gale"
    },
    {
      "given": "Jacob",
      "family": "Menick"
    },
    {
      "given": "Pablo Samuel",
      "family": "Castro"
    },
    {
      "given": "Erich",
      "family": "Elsen"
    }
  ],
  "container-title": "Proceedings of the 37th International Conference on Machine Learning",
  "volume": "119",
  "page": "2943-2952",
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
  "URL": "https://proceedings.mlr.press/v119/evci20a.html"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `PMLR (ICML 2020)` (`https://proceedings.mlr.press/v119/evci20a.html`; inspected verbatim PMLR abstract and BibTeX). Added outside the Milestone `M1` PRISMA screening funnel as a curated sparse-rewiring citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `21/25`, citation authority `23/25`, openness and reproducibility `22/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E and Appendix F Dynamic Sparse Training Lineage (`#sec-nn-foundations`, `#sec-coupled-nn-prior-art`) across **M3, M5**.

Introduces `RigL`, a dynamic sparse training algorithm that updates sparse network topology throughout training at fixed parameter and FLOP budgets by dropping low-magnitude weights and regrowing connections with highest instantaneous gradient magnitude. Specific anchor note: Upgraded from preprint to published ICML 2020 proceedings (`PMLR 119:2943-2952`) and cited in `#sec-nn-foundations` and `#sec-coupled-nn-prior-art` for fixed-budget prune-and-regrow sparse training. Source-specific methodological boundary: Demonstrated on large-scale stationary vision and language benchmarks (`ResNet-50`, `MobileNets`, `WikiText-103`) rather than small-sample financial timing.
