---
title: "An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling"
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
reference_key: "bai-2018-empirical-evaluation-tcn"
---
# An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling

This record registers and evaluates *An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bai, S., Kolter, J. Z., & Koltun, V. (2018). *An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling*. arXiv. Retrieved December 27, 2026, from [primary source](https://doi.org/10.48550/arxiv.1803.01271).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bai-2018-empirical-evaluation-tcn",
  "type": "report",
  "title": "An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling",
  "author": [
    {
      "given": "Shaojie",
      "family": "Bai"
    },
    {
      "given": "J. Zico",
      "family": "Kolter"
    },
    {
      "given": "Vladlen",
      "family": "Koltun"
    }
  ],
  "publisher": "arXiv",
  "issued": {
    "date-parts": [
      [
        2018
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
  "URL": "https://doi.org/10.48550/arxiv.1803.01271",
  "DOI": "10.48550/arxiv.1803.01271"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.1803.01271`, arXiv `1803.01271`, OpenAlex `W2792764867`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1072` characters of verbatim OpenAlex abstract text; `11688` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `93/100`: methodological rigor `22/25`, coupled-model relevance `22/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 16 & 18 Causal Dilated Temporal Convolutional Networks (`#fig-atlas-95`, `#fig-atlas-113`..`114`) across **M3, M5**.

Synthesizes Temporal Convolutional Networks (TCNs) combining strict causal padding, exponentially dilated 1D convolutions, weight normalization, and residual skip blocks for long-memory sequence forecasting. Specific anchor note: Directly governs Round 16's `Dilated multi-scale TDNN` (`study-95-atlas.pdf`) and the multi-horizon causal convolutional encoders evaluated across the `W x H` grid in Round 18 (`#fig-atlas-113`, `#fig-atlas-114`). Source-specific methodological boundary: Unrefereed preprint (`usable-preprint-caution`); exponentially dilated receptive fields efficiently span `63` to `252` trading days without recurrent unrolling, yet on non-stationary return windows linear lag projections achieved higher crossing and endpoint AUCs (`0.605` vs `0.499` in Round 16; `0.679` vs `0.597` in Round 18).
