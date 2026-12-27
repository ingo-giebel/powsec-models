---
title: "Randomly Permuted (t,m,s)-Nets and (t, s)-Sequences"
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
reference_key: "owen-1995-randomly-permuted-nets"
---
# Randomly Permuted (t,m,s)-Nets and (t, s)-Sequences

This record registers and evaluates *Randomly Permuted (t,m,s)-Nets and (t, s)-Sequences* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Owen, A. B. (1995). *Randomly Permuted (t,m,s)-Nets and (t, s)-Sequences*. Lecture notes in statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1007/978-1-4612-2552-2_19).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "owen-1995-randomly-permuted-nets",
  "type": "chapter",
  "title": "Randomly Permuted (t,m,s)-Nets and (t, s)-Sequences",
  "author": [
    {
      "given": "Art B.",
      "family": "Owen"
    }
  ],
  "container-title": "Lecture notes in statistics",
  "issued": {
    "date-parts": [
      [
        1995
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
  "URL": "https://doi.org/10.1007/978-1-4612-2552-2_19",
  "DOI": "10.1007/978-1-4612-2552-2_19"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1007/978-1-4612-2552-2_19`, OpenAlex `W1533955387`). Inspected registry bibliographic record, venue classification, and citation metadata (`550` recorded citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `969ad9b49bf9254b7e88edb92719849d66daa18131537e30f51aa434901deeec`) are staged outside version control under gitignored `literature/downloads/metadata/owen-1995-randomly-permuted-nets.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `90/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `23/25`, openness and reproducibility `18/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Specific anchor note: Owen (1995) foundational nested uniform scrambling of (t,m,s)-nets and (t,s)-sequences. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
