---
title: "Multilevel Monte Carlo for jump processes"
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
reference_key: "xia-2013-multilevel-monte-carlo"
---
# Multilevel Monte Carlo for jump processes

This record registers and evaluates *Multilevel Monte Carlo for jump processes* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Xia, Y. M. (2013). *Multilevel Monte Carlo for jump processes*. Oxford University Research Archive (ORA) (University of Oxford). Retrieved December 7, 2026, from [primary source](https://doi.org/10.5287/ora-2rakaakvb).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "xia-2013-multilevel-monte-carlo",
  "type": "article-journal",
  "title": "Multilevel Monte Carlo for jump processes",
  "author": [
    {
      "given": "Yuan Mei",
      "family": "Xia"
    }
  ],
  "container-title": "Oxford University Research Archive (ORA) (University of Oxford)",
  "issued": {
    "date-parts": [
      [
        2013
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
  "URL": "https://doi.org/10.5287/ora-2rakaakvb",
  "DOI": "10.5287/ora-2rakaakvb"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.5287/ora-2rakaakvb`, OpenAlex `W203304453`). Inspected abstract and bibliographic scope (1175 characters of registry abstract text; `5` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `92c5c8c08d2a1ba6f0269ea111cdac6238f0d385400f790383ee83ae0809293d`) are staged outside version control under gitignored `literature/downloads/metadata/xia-2013-multilevel-monte-carlo.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `70/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `9/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
