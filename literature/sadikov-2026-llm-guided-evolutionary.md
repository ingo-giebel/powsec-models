---
title: "LLM-Guided Evolutionary Program Synthesis for Quasi-Monte Carlo Design"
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
reference_key: "sadikov-2026-llm-guided-evolutionary"
---
# LLM-Guided Evolutionary Program Synthesis for Quasi-Monte Carlo Design

This record registers and evaluates *LLM-Guided Evolutionary Program Synthesis for Quasi-Monte Carlo Design* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sadikov, A. (2026). *LLM-Guided Evolutionary Program Synthesis for Quasi-Monte Carlo Design*. International Conference on Learning Representations. Retrieved December 7, 2026, from [primary source](https://doi.org/10.48550/arxiv.2510.03650).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sadikov-2026-llm-guided-evolutionary",
  "type": "paper-conference",
  "title": "LLM-Guided Evolutionary Program Synthesis for Quasi-Monte Carlo Design",
  "author": [
    {
      "given": "Amir",
      "family": "Sadikov"
    }
  ],
  "container-title": "International Conference on Learning Representations",
  "issued": {
    "date-parts": [
      [
        2026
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
  "URL": "https://doi.org/10.48550/arxiv.2510.03650",
  "DOI": "10.48550/arxiv.2510.03650"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.48550/arxiv.2510.03650`, arXiv `2510.03650`, OpenAlex `W4416373069`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `4454383` bytes, SHA-256 `df6c32df69a861c1164bf544a807d3f925ed223b12320f6f63b3f0c3a67adc5d`) and full registry metadata snapshot (SHA-256 `a062355639a0fff05c4ca0b3b818fca9d069c70b06ffbbc0accfb622945c70c1`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Peer-reviewed archival venue verified: International Conference on Learning Representations (ICLR 2026); the registry DOI `10.48550/arxiv.2510.03650` identifies the open arXiv edition of the same peer-reviewed paper, so the `usable-verified` gate rests on the archival venue rather than on the preprint server.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `74/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
