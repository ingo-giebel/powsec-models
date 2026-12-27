---
title: "Semi-Supervised Classification with Graph Convolutional Networks"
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
reference_key: "kipf-2017-semi-supervised-gcn"
---
# Semi-Supervised Classification with Graph Convolutional Networks

This record registers and evaluates *Semi-Supervised Classification with Graph Convolutional Networks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Kipf, T. N., & Welling, M. (2017). *Semi-Supervised Classification with Graph Convolutional Networks*. International Conference on Learning Representations. Retrieved December 27, 2026, from [primary source](https://doi.org/10.48550/arxiv.1609.02907).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "kipf-2017-semi-supervised-gcn",
  "type": "paper-conference",
  "title": "Semi-Supervised Classification with Graph Convolutional Networks",
  "author": [
    {
      "given": "Thomas N.",
      "family": "Kipf"
    },
    {
      "given": "Max",
      "family": "Welling"
    }
  ],
  "container-title": "International Conference on Learning Representations",
  "issued": {
    "date-parts": [
      [
        2017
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
  "URL": "https://doi.org/10.48550/arxiv.1609.02907",
  "DOI": "10.48550/arxiv.1609.02907"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.1609.02907`, arXiv `1609.02907`, OpenAlex `W2519887557`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`644` characters of verbatim OpenAlex abstract text; `47689` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `25/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 12 Industry Graph Network (`#fig-atlas-86`) & Appendix E Graph Lineage Synthesis across **M3, M5**.

Derives first-order localized spectral graph convolutions `H^(l+1) = sigma(D~^(-1/2) A~ D~^(-1/2) H^(l) W^(l))` for scalable relational message passing over graph-structured nodes. Specific anchor note: Directly underpins the `Industry graph network` tested across US equity industry portfolios in Round 12 (`study-86-atlas.pdf`) to evaluate whether cross-industry contagion message passing warns earlier of systemic equity collapses. Source-specific methodological boundary: Graph convolution adds predictive value when shocks propagate gradually along known sparse relational edges, whereas during macro liquidity panics cross-sector equity correlations jump toward unity almost simultaneously, leaving no reliable lead over aggregate volatility.
