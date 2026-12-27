---
title: "Learning representations by back-propagating errors"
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
reference_key: "rumelhart-1986-backpropagating-errors"
---
# Learning representations by back-propagating errors

This record registers and evaluates *Learning representations by back-propagating errors* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). *Learning representations by back-propagating errors*. Nature, *323*(6088), 533-536. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1038/323533a0).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "rumelhart-1986-backpropagating-errors",
  "type": "article-journal",
  "title": "Learning representations by back-propagating errors",
  "author": [
    {
      "given": "David E.",
      "family": "Rumelhart"
    },
    {
      "given": "Geoffrey E.",
      "family": "Hinton"
    },
    {
      "given": "Ronald J.",
      "family": "Williams"
    }
  ],
  "container-title": "Nature",
  "volume": "323",
  "issue": "6088",
  "page": "533-536",
  "issued": {
    "date-parts": [
      [
        1986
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
  "URL": "https://doi.org/10.1038/323533a0",
  "DOI": "10.1038/323533a0"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1038/323533a0`, OpenAlex `W1498436455`). Inspected bibliographic registry record, venue classification, and citation metadata (no verbatim registry abstract returned by Crossref or OpenAlex; `43425` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `89/100`: methodological rigor `25/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Dense Multilayer Perceptrons across Rounds 4-19 (Appendices D & E, `#fig-atlas-70`, `#fig-atlas-79`, `#fig-atlas-109`..`112`) across **M3, M5**.

Establishes reverse-mode chain-rule error backpropagation for training multilayer perceptrons to discover internal distributed representations across hidden units. Specific anchor note: Provides the foundational training rule for every dense return, volatility, crash-alarm (`Bubble` `#fig-atlas-109`, `Storm` `#fig-atlas-110`), and century-equity (`#fig-atlas-79`, `#fig-atlas-112`) multilayer perceptron benchmarked across Appendices D and E. Source-specific methodological boundary: Gradient-trained hidden representations generalize reliably when sample size far exceeds effective capacity under stationary i.i.d. sampling, whereas on short overlapping 30-day financial return histories (`~2,000` training days) dense MLPs memorize non-repeating macro patterns and degrade simple statistical rhythms in 7 of 8 hybrids.
