---
title: "HyperNetworks"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-27"
reference_key: "ha-2017-hypernetworks"
---
# HyperNetworks

This record registers and evaluates *HyperNetworks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ha, D., Dai, A. M., & Le, Q. V. (2017). *HyperNetworks*. International Conference on Learning Representations. Retrieved December 27, 2026, from [primary source](https://doi.org/10.48550/arxiv.1609.09106).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ha-2017-hypernetworks",
  "type": "paper-conference",
  "title": "HyperNetworks",
  "author": [
    {
      "given": "David",
      "family": "Ha"
    },
    {
      "given": "Andrew M.",
      "family": "Dai"
    },
    {
      "given": "Quoc V.",
      "family": "Le"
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
  "URL": "https://doi.org/10.48550/arxiv.1609.09106",
  "DOI": "10.48550/arxiv.1609.09106"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.1609.09106`, arXiv `1609.09106`, OpenAlex `W4394642966`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1221` characters of verbatim OpenAlex abstract text; `1671` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `23/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 15 Context Hypernetwork (`#fig-atlas-89`) & Appendix E Synthesis across **M3, M5**.

Trains a secondary conditioning network (hypernetwork) to generate or modulate the weight matrices of a primary feedforward or recurrent network dynamically from context embeddings. Specific anchor note: Directly governs Round 15's `Context hypernetwork` (`study-89-atlas.pdf`), which conditioned predictive weights on rolling market-regime summaries across the century equity panel and multi-coin holdouts. Source-specific methodological boundary: Generating primary weights dynamically multiplies effective functional flexibility per regime observation; under rare financial crash transitions, context-conditioned weights overfit historical crisis signatures and fail validation on the known historical period (`0/4` Round 15 primaries passed).
