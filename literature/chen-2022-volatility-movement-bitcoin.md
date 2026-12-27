---
title: "Volatility Co-Movement between Bitcoin and Stablecoins: BEKK–GARCH and Copula–DCC–GARCH Approaches"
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
reference_key: "chen-2022-volatility-movement-bitcoin"
---
# Volatility Co-Movement between Bitcoin and Stablecoins: BEKK–GARCH and Copula–DCC–GARCH Approaches

This record registers and evaluates *Volatility Co-Movement between Bitcoin and Stablecoins: BEKK–GARCH and Copula–DCC–GARCH Approaches* within the Milestone `M1` scientific prior-art corpus of PoW Security Models, documents its verified bibliographic provenance, and bounds its modeling application and methodological limits; [README](README.md) indexes all literature records.

## 1. Citation

Chen, K., & Chang, S. (2022). *Volatility Co-Movement between Bitcoin and Stablecoins: BEKK–GARCH and Copula–DCC–GARCH Approaches*. Axioms. Retrieved December 7, 2026, from [primary source](https://doi.org/10.3390/axioms11060259).

## 2. Canonical CSL-JSON

Listing 1 gives the canonical metadata of the source in CSL-JSON.

```json
{
  "id": "chen-2022-volatility-movement-bitcoin",
  "type": "article-journal",
  "title": "Volatility Co-Movement between Bitcoin and Stablecoins: BEKK\u2013GARCH and Copula\u2013DCC\u2013GARCH Approaches",
  "author": [
    {
      "given": "Kuo\u2010Shing",
      "family": "Chen"
    },
    {
      "given": "Shen\u2010Ho",
      "family": "Chang"
    }
  ],
  "container-title": "Axioms",
  "issued": {
    "date-parts": [
      [
        2022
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
  "URL": "https://doi.org/10.3390/axioms11060259",
  "DOI": "10.3390/axioms11060259"
}
```

**Listing 1.** CSL-JSON metadata of the source.

## 3. Inspected scope

Verified on `2026-12-07` via `OpenAlex` (DOI `10.3390/axioms11060259`, OpenAlex `W4281824856`). Inspected abstract and bibliographic scope (1117 characters of registry abstract text; `27` recorded scholarly citations at verification). Authoritative bibliographic metadata and abstract provenance (SHA-256 `5e0eec5f8b5ffca68ff5d4ec14aa4302bbfd7af94e35bea9e627949b9a7d13a7`) are staged outside version control under gitignored `literature/downloads/metadata/chen-2022-volatility-movement-bitcoin.json`; direct unauthenticated full-text PDF download was unavailable or publisher-restricted at verification time.

## 4. Project use and limits

Assigned evaluation status **Tier A** (composite score `75/100`: methodological rigor `21/25`, coupled-model relevance `14/25`, citation authority `15/25`, openness and reproducibility `25/25`; evidentiary screening gate `usable-verified`). Mapped to **Pillar `P05`** (*Jump-Diffusion Processes, Stochastic Volatility, and Brownian-Bridge Extrema*), supporting **Cross-Asset Exogenous Price Core & M3 Conjugate Jump-Posterior Hindcast** across **M0, M2 (Gates M2.1 & M2.3), M3**.

**Topic inclusion rationale (pillar scope, not an individual claim of this source):** Establishes discontinuous jump-diffusion return laws, exact jump-time-segmented Brownian-bridge intra-step barrier/minimum sampling, and conjugate Poisson-Gaussian conditional jump-posterior updating with certified tail-truncation error bounds. Pillar methodological boundary: Option-implied risk-neutral jump intensities differ from physical forecast intensities, and exact constant-volatility Brownian-bridge segment laws do not generalize unadjusted to arbitrary continuous intra-step stochastic volatility or infinite-activity Levy processes.
