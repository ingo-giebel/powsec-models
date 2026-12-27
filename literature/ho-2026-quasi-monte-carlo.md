---
title: "Quasi-Monte Carlo with One Categorical Variable"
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
reference_key: "ho-2026-quasi-monte-carlo"
---
# Quasi-Monte Carlo with One Categorical Variable

This record registers and evaluates *Quasi-Monte Carlo with One Categorical Variable* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Ho, V. N. P., Owen, A. B., & Pan, Z. (2026). *Quasi-Monte Carlo with One Categorical Variable*. Journal of Computational and Graphical Statistics. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1080/10618600.2026.2656377).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "ho-2026-quasi-monte-carlo",
  "type": "article-journal",
  "title": "Quasi-Monte Carlo with One Categorical Variable",
  "author": [
    {
      "given": "Valerie N. P.",
      "family": "Ho"
    },
    {
      "given": "Art B.",
      "family": "Owen"
    },
    {
      "given": "Zexin",
      "family": "Pan"
    }
  ],
  "container-title": "Journal of Computational and Graphical Statistics",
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
  "URL": "https://doi.org/10.1080/10618600.2026.2656377",
  "DOI": "10.1080/10618600.2026.2656377"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1080/10618600.2026.2656377`, arXiv `2506.16582`, OpenAlex `W4417095443`). Inspected abstract and bibliographic scope (1041 characters of registry abstract text; `1` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `1298342` bytes, SHA-256 `6d5be3073ca15fa94059d3285697d52cd9709b2844ee53fe832a3ae039b819b6`) and full registry metadata snapshot (SHA-256 `5841c01bf38d91111d9229cf8edfd38a5b4598482c3c40eb1a86616c61b1352a`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `11/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P08`** (*Quasi-Monte Carlo, Scrambled Sobol Nets, and Global Sensitivity Analysis*), supporting **Simulation Runner & Bijective RQMC Sobol Variance-Attribution Analyzer** across **M2 (Gate M2.4), M4**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Governs power-of-two Sobol (t,m,s)-net construction with high-dimensional direction numbers, independent Owen nested uniform scrambles for confidence-interval estimation, and Saltelli/Jansen first-order and total-effect variance-based sensitivity estimators. Pillar methodological boundary: Discontinuous barrier, liquidation, and soft-fork indicator payoffs lack smooth bounded Hardy-Krause variation, so smooth-integrand O(N^-3/2) convergence rates cannot be assumed without empirical replicate CIs.
