---
title: "Low-variance estimation in the Plackett-Luce model via quasi-Monte Carlo sampling"
document_type: "reference-record"
status: "current"
version: "0.1.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-28"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "buchholz-2022-low-variance-estimation"
---
# Low-variance estimation in the Plackett-Luce model via quasi-Monte Carlo sampling

This record registers and evaluates *Low-variance estimation in the Plackett-Luce model via quasi-Monte Carlo sampling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Buchholz, A., Lichtenberg, J. M., Di Benedetto, G., Stein, Y., Bellini, V., & Ruffini, M. (2022). *Low-variance estimation in the Plackett-Luce model via quasi-Monte Carlo sampling*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2205.06024).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "buchholz-2022-low-variance-estimation",
  "type": "report",
  "title": "Low-variance estimation in the Plackett-Luce model via quasi-Monte Carlo sampling",
  "author": [
    {
      "given": "Alexander",
      "family": "Buchholz"
    },
    {
      "given": "Jan Malte",
      "family": "Lichtenberg"
    },
    {
      "given": "Giuseppe",
      "family": "Di Benedetto"
    },
    {
      "given": "Yannik",
      "family": "Stein"
    },
    {
      "given": "Vito",
      "family": "Bellini"
    },
    {
      "given": "Matteo",
      "family": "Ruffini"
    }
  ],
  "publisher": "arXiv",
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
  "URL": "https://doi.org/10.48550/arxiv.2205.06024",
  "DOI": "10.48550/arxiv.2205.06024"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2205.06024`, arXiv `2205.06024`, OpenAlex `W4280521429`). Inspected abstract and bibliographic scope (1140 characters of registry abstract text; `12` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `652591` bytes, SHA-256 `10d8e494796a5c79f8a990fb2f5605b7735acea62a16db3e3d19828f77e472c4`) and full registry metadata snapshot (SHA-256 `fa97f7962e7d44ea24e63eef9b6cc52be3c1eaadf3e697c5993436a064d8c503`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `68/100`: methodological rigor `15/25`, coupled-model relevance `15/25`, citation authority `13/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
