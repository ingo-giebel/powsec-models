---
title: "Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method"
document_type: "reference-record"
status: "current"
version: "0.1.1"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "wei-2020-multi-stage-sensitivity"
---
# Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method

This record registers and evaluates *Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Wei, S., Li, Y., Gao, X., Lee, K. Y., & Sun, L. N. (2020). *Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method*. Journal of Modern Power Systems and Clean Energy. Retrieved December 7, 2026, from [primary source](https://doi.org/10.35833/mpce.2020.000134).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "wei-2020-multi-stage-sensitivity",
  "type": "article-journal",
  "title": "Multi-stage Sensitivity Analysis of Distributed Energy Systems: A Variance-based Sobol Method",
  "author": [
    {
      "given": "Shangshang",
      "family": "Wei"
    },
    {
      "given": "Yiguo",
      "family": "Li"
    },
    {
      "given": "Xianhua",
      "family": "Gao"
    },
    {
      "given": "Kwang Y.",
      "family": "Lee"
    },
    {
      "given": "Li Ning",
      "family": "Sun"
    }
  ],
  "container-title": "Journal of Modern Power Systems and Clean Energy",
  "issued": {
    "date-parts": [
      [
        2020
      ]
    ]
  },
  "accessed": {
    "date-parts": [
      [
        2026,
        12,
        7
      ]
    ]
  },
  "URL": "https://doi.org/10.35833/mpce.2020.000134",
  "DOI": "10.35833/mpce.2020.000134"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.35833/mpce.2020.000134`, OpenAlex `W3087955945`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `30` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1910846` bytes, SHA-256 `4dfee57636439837e6f51092dcec6414fe60891251074b88aeb53a2be23fcc19`) and full registry metadata snapshot (SHA-256 `efc2892dac7f76e6a1a9bf459d6862cab92b32fd065dfec03816ee6711c068ee`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
