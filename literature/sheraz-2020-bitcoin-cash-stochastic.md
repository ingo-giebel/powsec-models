---
title: "Bitcoin Cash: Stochastic Models of Fat-Tail Returns and Risk Modeling"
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
reference_key: "sheraz-2020-bitcoin-cash-stochastic"
---
# Bitcoin Cash: Stochastic Models of Fat-Tail Returns and Risk Modeling

This record registers and evaluates *Bitcoin Cash: Stochastic Models of Fat-Tail Returns and Risk Modeling* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Sheraz, M., & Dedu, S. (2020). *Bitcoin Cash: Stochastic Models of Fat-Tail Returns and Risk Modeling*. ECONOMIC COMPUTATION AND ECONOMIC CYBERNETICS STUDIES AND RESEARCH. Retrieved December 7, 2026, from [primary source](https://doi.org/10.24818/18423264/54.3.20.03).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "sheraz-2020-bitcoin-cash-stochastic",
  "type": "article-journal",
  "title": "Bitcoin Cash: Stochastic Models of Fat-Tail Returns and Risk Modeling",
  "author": [
    {
      "given": "Muhammad",
      "family": "Sheraz"
    },
    {
      "given": "Silvia",
      "family": "Dedu"
    }
  ],
  "container-title": "ECONOMIC COMPUTATION AND ECONOMIC CYBERNETICS STUDIES AND RESEARCH",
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
  "URL": "https://doi.org/10.24818/18423264/54.3.20.03",
  "DOI": "10.24818/18423264/54.3.20.03"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.24818/18423264/54.3.20.03`, OpenAlex `W3088935834`). Inspected abstract and bibliographic scope (910 characters of registry abstract text; `15` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `12207f6fd41953365f67fc3918571171e5a9d2bbeab7e3465ca7ceab49beae05`) are staged outside version control under gitignored `literature/downloads/metadata/sheraz-2020-bitcoin-cash-stochastic.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `72/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `12/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
