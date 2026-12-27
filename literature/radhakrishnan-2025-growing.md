---
title: "Growing neural networks: dynamic evolution through gradient descent"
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
reference_key: "radhakrishnan-2025-growing"
---
# Growing neural networks: dynamic evolution through gradient descent

This record registers and evaluates *Growing neural networks: dynamic evolution through gradient descent* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Radhakrishnan, A., Lindner, J. F., Miller, S. T., Sinha, S., & Ditto, W. L. (2025). *Growing neural networks: dynamic evolution through gradient descent*. Proceedings of the Royal Society A: Mathematical, Physical and Engineering Sciences, *481*(2318). Retrieved December 27, 2026, from [primary source](https://doi.org/10.1098/rspa.2025.0222).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "radhakrishnan-2025-growing",
  "type": "article-journal",
  "title": "Growing neural networks: dynamic evolution through gradient descent",
  "author": [
    {
      "given": "Anil",
      "family": "Radhakrishnan"
    },
    {
      "given": "John F.",
      "family": "Lindner"
    },
    {
      "given": "Scott T.",
      "family": "Miller"
    },
    {
      "given": "Sudeshna",
      "family": "Sinha"
    },
    {
      "given": "William L.",
      "family": "Ditto"
    }
  ],
  "container-title": "Proceedings of the Royal Society A: Mathematical, Physical and Engineering Sciences",
  "volume": "481",
  "issue": "2318",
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
  "URL": "https://doi.org/10.1098/rspa.2025.0222",
  "DOI": "10.1098/rspa.2025.0222"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1098/rspa.2025.0222`, OpenAlex `W4412438781`; inspected verbatim OpenAlex abstract; `6` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated constructive-network citation-verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `82/100`: methodological rigor `23/25`, coupled-model relevance `21/25`, citation authority `17/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E and Appendix F Constructive Growth Lineage (`#sec-nn-foundations`, `#sec-coupled-nn-prior-art`) across **M3, M5**.

Presents two gradient-descent mechanisms—an auxiliary size-control weight and a controller-generated neuron-participation mask—for dynamically growing small neural networks into larger ones during training on nonlinear regression and classification tasks. Specific anchor note: Cited in `#sec-nn-foundations` and `#sec-coupled-nn-prior-art` specifically for gradient-driven network growth; the authors grow neurons and connections only and explicitly leave pruning to future work. Source-specific methodological boundary: Evaluated on stationary nonlinear regression and classification benchmarks rather than non-stationary daily financial allocation.
