---
title: "Approximation and Calibration of Short-Term Implied Volatilities Under Jump-Diffusion Stochastic Volatility"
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
reference_key: "medvedev-2006-approximation-calibration"
---
# Approximation and Calibration of Short-Term Implied Volatilities Under Jump-Diffusion Stochastic Volatility

This record registers and evaluates *Approximation and Calibration of Short-Term Implied Volatilities Under Jump-Diffusion Stochastic Volatility* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Medvedev, A., & Scaillet, O. (2006). *Approximation and Calibration of Short-Term Implied Volatilities Under Jump-Diffusion Stochastic Volatility*. Review of Financial Studies. Retrieved December 7, 2026, from [primary source](https://doi.org/10.1093/rfs/hhl013).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "medvedev-2006-approximation-calibration",
  "type": "article-journal",
  "title": "Approximation and Calibration of Short-Term Implied Volatilities Under Jump-Diffusion Stochastic Volatility",
  "author": [
    {
      "given": "Alexey",
      "family": "Medvedev"
    },
    {
      "given": "Olivier",
      "family": "Scaillet"
    }
  ],
  "container-title": "Review of Financial Studies",
  "issued": {
    "date-parts": [
      [
        2006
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
  "URL": "https://doi.org/10.1093/rfs/hhl013",
  "DOI": "10.1093/rfs/hhl013"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.1093/rfs/hhl013`, OpenAlex `W3124517116`). Inspected abstract and bibliographic scope (650 characters of registry abstract text; `131` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `0fc013bc0490cb58264253328088c1000a18c1bd1f0fe29cb20d28bbfc881c54`) are staged outside version control under gitignored `literature/downloads/metadata/medvedev-2006-approximation-calibration.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `77/100`: methodological rigor `21/25`, coupled-model relevance `15/25`, citation authority `16/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
