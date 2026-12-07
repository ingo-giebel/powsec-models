---
title: "Practical Hash-based Owen Scrambling"
document_type: "reference-record"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-07"
design_authority: "Ingo Giebel"
parent: "README.md"
last_verified: "2026-12-07"
reference_key: "burley-2020-practical-hash-owen-scrambling"
---
# Practical Hash-based Owen Scrambling

This record registers and evaluates *Practical Hash-based Owen Scrambling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Burley, B. (2020). *Practical Hash-based Owen Scrambling*. Journal of Computer Graphics Techniques (JCGT). Retrieved December 7, 2026, from [primary source](https://jcgt.org/published/0009/04/01/paper.pdf).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "burley-2020-practical-hash-owen-scrambling",
  "type": "article-journal",
  "title": "Practical Hash-based Owen Scrambling",
  "author": [
    {
      "given": "Brent",
      "family": "Burley"
    }
  ],
  "container-title": "Journal of Computer Graphics Techniques (JCGT)",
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
  "URL": "https://jcgt.org/published/0009/04/01/paper.pdf"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `JCGT Archival Journal` (canonical URL `https://jcgt.org/published/0009/04/01/paper.pdf`). Inspected abstract and bibliographic scope (211 characters of registry abstract text; `120` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `2004409` bytes, SHA-256 `a9a2ec8485a9ef79ef4c1298adb8e58f2a7ca88a6b5a386dc64189954be0f7f3`) and full registry metadata snapshot (SHA-256 `df082127031c94d21e3b7ce75b4f68ab2184389afccd6eda0ca1af0b08da9015`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `92/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `19/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Stateless integer-hash formulation of nested Owen scrambling for power-of-two Sobol (t,m,s)-nets avoiding explicit permutation-tree memory allocation while preserving replicate randomization for RQMC error bars. Methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
