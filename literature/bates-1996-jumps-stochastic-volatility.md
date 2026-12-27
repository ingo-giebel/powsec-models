---
title: "Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options"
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
reference_key: "bates-1996-jumps-stochastic-volatility"
---
# Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options

This record registers and evaluates *Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Bates, D. S. (1996). *Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/9.1.69).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "bates-1996-jumps-stochastic-volatility",
  "type": "article-journal",
  "title": "Jumps and Stochastic Volatility: Exchange Rate Processes Implicit in Deutsche Mark Options",
  "author": [
    {
      "given": "David S.",
      "family": "Bates"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        1996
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
  "URL": "https://doi.org/10.1093/rfs/9.1.69",
  "DOI": "10.1093/rfs/9.1.69"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/9.1.69`, OpenAlex `W3124475197`). Inspected abstract and bibliographic scope (767 characters of registry abstract text; `2646` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `68ccd77a26d9762c9ff7a496938a5ae7cb83286ca1eff99244c0a9417d3c0f30`) are staged outside version control under gitignored `literature/downloads/metadata/bates-1996-jumps-stochastic-volatility.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier S** (composite score `94/100`: methodological rigor `24/25`, coupled-model relevance `25/25`, citation authority `25/25`, openness and reproducibility `20/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Specific anchor note: Bates (1996) joint stochastic-volatility and jump-diffusion dynamics. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
