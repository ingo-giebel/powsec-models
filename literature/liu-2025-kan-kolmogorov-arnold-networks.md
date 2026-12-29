---
title: "KAN: Kolmogorov-Arnold Networks"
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
reference_key: "liu-2025-kan-kolmogorov-arnold-networks"
---
# KAN: Kolmogorov-Arnold Networks

This record registers and evaluates *KAN: Kolmogorov-Arnold Networks* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, Z., Wang, Y., Vaidya, S., Ruehle, F., Halverson, J., Soljačić, M., Hou, T. Y., & Tegmark, M. (2025). *KAN: Kolmogorov-Arnold Networks*. International Conference on Learning Representations, 70367-70413. Retrieved December 27, 2026, from [primary source](https://doi.org/10.48550/arxiv.2404.19756).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2025-kan-kolmogorov-arnold-networks",
  "type": "paper-conference",
  "title": "KAN: Kolmogorov-Arnold Networks",
  "author": [
    {
      "given": "Ziming",
      "family": "Liu"
    },
    {
      "given": "Yixuan",
      "family": "Wang"
    },
    {
      "given": "Sachin",
      "family": "Vaidya"
    },
    {
      "given": "Fabian",
      "family": "Ruehle"
    },
    {
      "given": "James",
      "family": "Halverson"
    },
    {
      "given": "Marin",
      "family": "Solja\u010di\u0107"
    },
    {
      "given": "Thomas Y.",
      "family": "Hou"
    },
    {
      "given": "Max",
      "family": "Tegmark"
    }
  ],
  "container-title": "International Conference on Learning Representations",
  "page": "70367-70413",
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
  "URL": "https://doi.org/10.48550/arxiv.2404.19756",
  "DOI": "10.48550/arxiv.2404.19756"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `OpenAlex and arXiv` (DOI `10.48550/arxiv.2404.19756`, arXiv `2404.19756`, OpenAlex `W4396821501`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1147` characters of verbatim OpenAlex abstract text; `5269` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live OpenAlex and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `23/25`, coupled-model relevance `21/25`, citation authority `24/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Rounds 15 & 19 Learnable Basis-Activation Networks (`MORPHACT_BASIS`, `MORPHACT_BASIS_POLICY`, `#fig-atlas-92`, `#fig-atlas-119`) across **M3, M5**.

Replaces fixed node activation functions with learnable univariate spline or basis functions parameterized on edges, motivated by the Kolmogorov-Arnold representation theorem for compact symbolic and PDE approximation. Specific anchor note: Directly motivates the learnable basis-morphing activation architectures tested on century equity crash detection in Round 15 (`study-92-atlas.pdf`) and direct multi-asset allocation in Round 19 (`study-119-atlas.pdf`). Source-specific methodological boundary: Learnable edge/node basis expansions excel on noiseless low-dimensional physical laws (`SNR -> infinity`), whereas on heteroskedastic financial features localized spline/basis coefficients fit tail quirks in training windows and yield zero gain on the known historical period over fixed-activation twins (`p_Holm >= 0.701`).
