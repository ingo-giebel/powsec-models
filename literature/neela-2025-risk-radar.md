---
title: "Systemic Risk Radar: A Multi-Layer Graph Framework for Early Market Crash Warning"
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
reference_key: "neela-2025-risk-radar"
---
# Systemic Risk Radar: A Multi-Layer Graph Framework for Early Market Crash Warning

This record registers and evaluates *Systemic Risk Radar: A Multi-Layer Graph Framework for Early Market Crash Warning* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Neela, S. (2025). *Systemic Risk Radar: A Multi-Layer Graph Framework for Early Market Crash Warning*. arXiv. Retrieved December 27, 2026, from [primary source](https://arxiv.org/abs/2512.17185).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "neela-2025-risk-radar",
  "type": "report",
  "title": "Systemic Risk Radar: A Multi-Layer Graph Framework for Early Market Crash Warning",
  "author": [
    {
      "given": "Sandeep",
      "family": "Neela"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:2512.17185",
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
  "URL": "https://arxiv.org/abs/2512.17185",
  "DOI": "10.48550/arxiv.2512.17185"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.2512.17185`, arXiv `2512.17185`, OpenAlex `W7116839856`; inspected verbatim OpenAlex abstract; `0` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated graph-network citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `14/25`, coupled-model relevance `20/25`, citation authority `12/25`, openness and reproducibility `22/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E Graph Message-Passing Prior Art (`#sec-nn-foundations`) across **M3, M5**.

Presents `Systemic Risk Radar`, a single-author preprint prototype modeling financial markets as multi-layer graphs and comparing snapshot GNNs, a simplified temporal GNN prototype, logistic regression, and random forests across three historical crises (Dot-com, GFC, COVID-19). Specific anchor note: Cited in `#sec-nn-foundations` strictly as an exploratory research prototype for multi-layer systemic risk monitoring, not as an industrial production deployment. Source-specific methodological boundary: Unrefereed single-author preprint evaluated retrospectively on three historical episodes without live production evidence.
