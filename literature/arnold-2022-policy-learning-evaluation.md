---
title: "Policy Learning and Evaluation with Randomized Quasi-Monte Carlo"
document_type: "reference-record"
status: "current"
version: "0.1.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "arnold-2022-policy-learning-evaluation"
---
# Policy Learning and Evaluation with Randomized Quasi-Monte Carlo

This record registers and evaluates *Policy Learning and Evaluation with Randomized Quasi-Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Arnold, S. M. R., L’Ecuyer, P., Chen, L., Chen, Y., & Sha, F. (2022). *Policy Learning and Evaluation with Randomized Quasi-Monte Carlo*. International Conference on Artificial Intelligence and Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2202.07808).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "arnold-2022-policy-learning-evaluation",
  "type": "paper-conference",
  "title": "Policy Learning and Evaluation with Randomized Quasi-Monte Carlo",
  "author": [
    {
      "given": "S\u00e9bastien M. R.",
      "family": "Arnold"
    },
    {
      "given": "Pierre",
      "family": "L\u2019Ecuyer"
    },
    {
      "given": "Liyu",
      "family": "Chen"
    },
    {
      "given": "Yifan",
      "family": "Chen"
    },
    {
      "given": "Fei",
      "family": "Sha"
    }
  ],
  "container-title": "International Conference on Artificial Intelligence and Statistics",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.48550/arxiv.2202.07808",
  "DOI": "10.48550/arxiv.2202.07808"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2202.07808`, arXiv `2202.07808`, OpenAlex `W4221158793`). Inspected abstract and bibliographic scope (875 characters of registry abstract text; `5` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `11801984` bytes, SHA-256 `3793c6d19d4851591ebb03c0f06c490866b36af48b6fb4656718a7706f27d33f`) and full registry metadata snapshot (SHA-256 `484fd007e710aa4a3234feae6b82355bbf049509ae0bfb0d03170c1f82c72a97`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: International Conference on Artificial Intelligence and Statistics (AISTATS 2022, Proceedings of Machine Learning Research); the registry DOI `10.48550/arxiv.2202.07808` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
