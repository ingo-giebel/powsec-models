---
title: "Deep Residual Learning for Image Recognition"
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
reference_key: "he-2016-deep-residual-learning"
---
# Deep Residual Learning for Image Recognition

This record registers and evaluates *Deep Residual Learning for Image Recognition* within the scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its neural-architecture application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

He, K., Zhang, X., Ren, S., & Sun, J. (2016). *Deep Residual Learning for Image Recognition*. 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 770-778. Retrieved December 27, 2026, from [primary source](https://doi.org/10.1109/CVPR.2016.90).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "he-2016-deep-residual-learning",
  "type": "paper-conference",
  "title": "Deep Residual Learning for Image Recognition",
  "author": [
    {
      "given": "Kaiming",
      "family": "He"
    },
    {
      "given": "Xiangyu",
      "family": "Zhang"
    },
    {
      "given": "Shaoqing",
      "family": "Ren"
    },
    {
      "given": "Jian",
      "family": "Sun"
    }
  ],
  "container-title": "2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR)",
  "page": "770-778",
  "issued": {
    "date-parts": [
      [
        2016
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
  "URL": "https://doi.org/10.1109/CVPR.2016.90",
  "DOI": "10.1109/CVPR.2016.90"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-27` via `Crossref, OpenAlex, and arXiv` (DOI `10.1109/CVPR.2016.90`, arXiv `1512.03385`, OpenAlex `W2194775991`). Inspected verbatim OpenAlex registry abstract and bibliographic scope (`1293` characters of verbatim OpenAlex abstract text; `299419` recorded scholarly citations in OpenAlex on `2026-12-27`). Verified directly against live Crossref, OpenAlex, and arXiv registry endpoints during the Wave-2 neural-architecture and coupled-policy prior-art expansion; raw full-text artifacts and local registry snapshots remain outside version control under gitignored `literature/downloads/`.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `95/100`: methodological rigor `25/25`, coupled-model relevance `21/25`, citation authority `25/25`, openness and reproducibility `24/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P09`** (*Strictly Proper Scoring Rules, Tail-Risk Backtesting, and Vintage Econometrics*), supporting Residual Skip Networks & Statistical-Residual Hybrids across Rounds 5, 7, 13 & 16 (`#fig-atlas-64`, `#fig-atlas-72`..`73`, `#fig-atlas-95`, `#fig-atlas-111`) across **M3, M5**.

Reformulates neural layers as additive residual perturbations `y = x + F(x)` around identity skip pathways, preventing deeper networks from degrading baseline accuracy and allowing zero-initialized residual corrections. Specific anchor note: Directly motivates both internal residual blocks (`#fig-atlas-64`, `#fig-atlas-95`) and our statistical-plus-neural residual hybrids that initialize at zero correction around HAR or the learned four-year rhythm (`#fig-atlas-72`, `#fig-atlas-73`, `#fig-atlas-111`). Source-specific methodological boundary: Identity skip connections guarantee clean optimization at training time, but on low-SNR financial series an unconstrained residual branch `F(x)` still fits in-sample noise unless heavily shrunk toward zero (`57`-weight Design 4 vs `1,441`-weight Design 3 in Appendix D).
