---
title: "The computation of Greeks with multilevel Monte Carlo"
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
reference_key: "burgos-2014-computation-greeks-multilevel"
---
# The computation of Greeks with multilevel Monte Carlo

This record registers and evaluates *The computation of Greeks with multilevel Monte Carlo* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Burgos, S. (2014). *The computation of Greeks with multilevel Monte Carlo*. arXiv. Retrieved December 7, 2026, from [primary source](https://doi.org/10.5287/ora-no8pqnad5).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "burgos-2014-computation-greeks-multilevel",
  "type": "report",
  "title": "The computation of Greeks with multilevel Monte Carlo",
  "author": [
    {
      "given": "Sylvestre",
      "family": "Burgos"
    }
  ],
  "publisher": "arXiv",
  "number": "arXiv:1102.1348",
  "issued": {
    "date-parts": [
      [
        2014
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
  "URL": "https://doi.org/10.5287/ora-no8pqnad5",
  "DOI": "10.5287/ora-no8pqnad5"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5287/ora-no8pqnad5`, arXiv `1102.1348`, OpenAlex `W3121662808`). Inspected abstract and bibliographic scope (1200 characters of registry abstract text; `2` recorded scholarly citations at verification). A verified local artifact (`application/pdf`, `280848` bytes, SHA-256 `5b4ea808d2593a308d56facccb04a9693a4fa5b595a9ae84db0ca45d2f8709b9`) and full registry metadata snapshot (SHA-256 `24871780dbb8893d468332767ff5f7784d90fbe85f1bb2863be37abef476c37e`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion. Author or venue metadata was corrected on `2026-12-28` against the DOI registry record, arXiv listing, or staged title page.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `62/100`: methodological rigor `15/25`, coupled-model relevance `13/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-preprint-caution`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
