---
title: "Quasi-Newton Quasi-Monte Carlo for variational Bayes"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-27"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "liu-2021-quasi-newton-quasi"
---
# Quasi-Newton Quasi-Monte Carlo for variational Bayes

This record registers and evaluates *Quasi-Newton Quasi-Monte Carlo for variational Bayes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Liu, S., & Owen, A. B. (2021). *Quasi-Newton Quasi-Monte Carlo for variational Bayes*. Journal of Machine Learning Research. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2104.02865).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "liu-2021-quasi-newton-quasi",
  "type": "article-journal",
  "title": "Quasi-Newton Quasi-Monte Carlo for variational Bayes",
  "author": [
    {
      "given": "Sifan",
      "family": "Liu"
    },
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "Journal of Machine Learning Research",
  "issued": {
    "date-parts": [
      [
        2021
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
  "URL": "https://doi.org/10.48550/arxiv.2104.02865",
  "DOI": "10.48550/arxiv.2104.02865"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2104.02865`, arXiv `2104.02865`, OpenAlex `W3205048900`). Inspected abstract and bibliographic scope (830 characters of registry abstract text; `21` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `902689` bytes, SHA-256 `720000c982bb2b07ab67faae6a95c413bdea113ab15580d2bcc092ad3ebf100a`) and full registry metadata snapshot (SHA-256 `fd078eae28a7225433781dcd3209200d3693bc968ca9d5feb2d378aa8986962b`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: Journal of Machine Learning Research (JMLR); the registry DOI `10.48550/arxiv.2104.02865` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `13/25`, citation authority `14/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
