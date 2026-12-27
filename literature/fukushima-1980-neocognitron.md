---
title: "Neocognitron: A Self-Organizing Neural Network Model for a Mechanism of Pattern Recognition Unaffected by Shift in Position"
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
reference_key: "fukushima-1980-neocognitron"
---
# Neocognitron: A Self-Organizing Neural Network Model for a Mechanism of Pattern Recognition Unaffected by Shift in Position

This record registers and evaluates *Neocognitron: A Self-Organizing Neural Network Model for a Mechanism of Pattern Recognition Unaffected by Shift in Position* within the curated post-`M1` prior-art additions of PoW Security Models (tracked separately from the screened Milestone `M1` corpus), documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Fukushima, K. (1980). *Neocognitron: A Self-Organizing Neural Network Model for a Mechanism of Pattern Recognition Unaffected by Shift in Position*. Biological Cybernetics, *36*(4), 193-202. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1007/BF00344251).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "fukushima-1980-neocognitron",
  "type": "article-journal",
  "title": "Neocognitron: A Self-Organizing Neural Network Model for a Mechanism of Pattern Recognition Unaffected by Shift in Position",
  "author": [
    {
      "given": "Kunihiko",
      "family": "Fukushima"
    }
  ],
  "container-title": "Biological Cybernetics",
  "volume": "36",
  "issue": "4",
  "page": "193-202",
  "issued": {
    "date-parts": [
      [
        1980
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
  "URL": "https://doi.org/10.1007/BF00344251",
  "DOI": "10.1007/BF00344251"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1007/BF00344251`, OpenAlex `W613766092`; `7897` recorded scholarly citations in OpenAlex on `2026-12-27`). Added outside the Milestone `M1` PRISMA screening funnel as a curated foundational neural-architecture verification record; raw full-text artifacts remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Appendix E Convolutional Lineage Verification (`#sec-nn-foundations`) across **M3, M5**.

Introduces hierarchical local receptive fields and spatial weight sharing across shift-invariant cell planes (`S`-cells and `C`-cells) for pattern recognition unaffected by position shifts. Specific anchor note: Establishes the early architectural weight-sharing precedent cited in Appendix E (`#sec-nn-foundations`) prior to gradient-trained Time-Delay Neural Networks (`waibel-1989-time-delay-neural-networks`) and convolutional networks (`lecun-1998-gradient-based-learning`). Source-specific methodological boundary: Unsupervised self-organizing spatial feature maps rely on shift-invariant geometric templates rather than non-stationary daily financial return series.
