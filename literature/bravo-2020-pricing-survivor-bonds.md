---
title: "Pricing Survivor Bonds with Affine-Jump Diffusion Models"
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
reference_key: "bravo-2020-pricing-survivor-bonds"
---
# Pricing Survivor Bonds with Affine-Jump Diffusion Models

This record registers and evaluates *Pricing Survivor Bonds with Affine-Jump Diffusion Models* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bravo, J. M. (2020). *Pricing Survivor Bonds with Affine-Jump Diffusion Models*. Portuguese National Funding Agency for Science, Research and Technology (RCAAP Project by FCT). Retrieved December 7, 2026, from [primary source](http://hdl.handle.net/10362/142029).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bravo-2020-pricing-survivor-bonds",
  "type": "article-journal",
  "title": "Pricing Survivor Bonds with Affine-Jump Diffusion Models",
  "author": [
    {
      "given": "Jorge Miguel",
      "family": "Bravo"
    }
  ],
  "container-title": "Portuguese National Funding Agency for Science, Research and Technology (RCAAP Project by FCT)",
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
  "URL": "http://hdl.handle.net/10362/142029"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (OpenAlex `W3188983937`). Inspected registry bibliographic record, venue classification, and citation metadata (`0` recorded citations at verification). A verified local artifact (`application/pdf`, `1437100` bytes, SHA-256 `d62896f4086aa63a03fabbd495da19aea9276df0894d509f6be1be62d570c8bc`) and full registry metadata snapshot (SHA-256 `2428651d44cd9689374ec337fad417a036277be0878120b514fe6e92bfe703fc`) are staged outside version control under gitignored `literature/downloads/` for centralized archival ingestion.

## 4. Project use and limits

Assigned evaluation status **Tier B** (composite score `61/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `8/25`, openness and reproducibility `17/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
