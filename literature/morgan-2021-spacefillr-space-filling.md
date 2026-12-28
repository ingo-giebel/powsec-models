---
title: "spacefillr: Space-Filling Random and Quasi-Random Sequences"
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
reference_key: "morgan-2021-spacefillr-space-filling"
---
# spacefillr: Space-Filling Random and Quasi-Random Sequences

This record registers and evaluates *spacefillr: Space-Filling Random and Quasi-Random Sequences* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Morgan-Wall, T. (2021). *spacefillr: Space-Filling Random and Quasi-Random Sequences*. CRAN. Retrieved December 7, 2026, from [primary source](https://doi.org/10.32614/cran.package.spacefillr).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "morgan-2021-spacefillr-space-filling",
  "type": "software",
  "title": "spacefillr: Space-Filling Random and Quasi-Random Sequences",
  "author": [
    {
      "given": "Tyler",
      "family": "Morgan-Wall"
    }
  ],
  "publisher": "CRAN",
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
  "URL": "https://doi.org/10.32614/cran.package.spacefillr",
  "DOI": "10.32614/cran.package.spacefillr"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.32614/cran.package.spacefillr`, OpenAlex `W4399637976`). Inspected abstract and bibliographic scope (738 characters of registry abstract text; `3` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `50875911d6837e530ce4f220edb46842b5ec482a8650611977fabf8309603ac3`) are staged outside version control under gitignored `literature/downloads/metadata/morgan-2021-spacefillr-space-filling.json`; unauthenticated publisher HTTP retrieval returned a landing, redirect, or anti-bot challenge shell rather than verifiable primary full text, so no local full-text artifact is claimed. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `73/100`: methodological rigor `21/25`, coupled-model relevance `17/25`, citation authority `10/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
