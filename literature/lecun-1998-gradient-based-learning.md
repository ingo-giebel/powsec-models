---
title: "Gradient-based learning applied to document recognition"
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
reference_key: "lecun-1998-gradient-based-learning"
---
# Gradient-based learning applied to document recognition

This record registers and evaluates *Gradient-based learning applied to document recognition* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

LeCun, Y., Bottou, L., Bengio, Y., & Haffner, P. (1998). *Gradient-based learning applied to document recognition*. Proceedings of the IEEE, *86*(11), 2278-2324. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1109/5.726791).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "lecun-1998-gradient-based-learning",
  "type": "article-journal",
  "title": "Gradient-based learning applied to document recognition",
  "author": [
    {
      "given": "Yann",
      "family": "LeCun"
    },
    {
      "given": "L\u00e9on",
      "family": "Bottou"
    },
    {
      "given": "Yoshua",
      "family": "Bengio"
    },
    {
      "given": "Patrick",
      "family": "Haffner"
    }
  ],
  "container-title": "Proceedings of the IEEE",
  "volume": "86",
  "issue": "11",
  "page": "2278-2324",
  "issued": {
    "date-parts": [
      [
        1998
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
  "URL": "https://doi.org/10.1109/5.726791",
  "DOI": "10.1109/5.726791"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref and OpenAlex` (DOI `10.1109/5.726791`, OpenAlex `W2112796928`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1510` characters of verbatim OpenAlex abstract text; `77367` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref and OpenAlex registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `91/100`: methodological rigor `25/25`, coupled-model relevance `20/25`, citation authority `25/25`, openness and reproducibility `21/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Round 5 2D Convolutional Price-Image Volatility Network (`#fig-atlas-65`) & Appendix E Synthesis across **M3, M5**.

Establishes hierarchical convolutional neural networks combining local receptive fields, spatial weight sharing, and subsampling trained end-to-end by gradient descent. Specific anchor note: Directly underpins the 2D convolutional price-image architecture tested on daily-by-hourly intraday Bitcoin volatility grids in Round 5 (`study-65-atlas.pdf`) and the convolutional lineage synthesis in Appendix E (`#sec-nn-foundations`). Source-specific methodological boundary: Two-dimensional spatial convolutions exploit local translation equivariance and high pixel SNR in natural images, whereas reshaped day-by-hour return matrices exhibit heteroskedastic jumps and calendar artifacts that local 2D kernels do not forecast better than linear HAR.
